# DACBench 实验选择与逐步最优动作的验证

2026 年 12 月 15 日 · Agent Paper B / C 研究备忘录

**建议先采用 LeadingOnes，再加一个使用相同翻位动作的 OneMax 对照。** 前者可以检验一个控制器能否学会随状态变化的最优动作，后者可以检验它能否在必要时放弃眼前收益。若限定使用 DACBench 中已有的优化器，第二项可改为离散化的 ToySGD 二次函数实验。OneMax 和后文的两个改造实验均需单独标明来源与改动。

本次查阅了 [DACBench 的七类任务](https://automl.github.io/DACBench/main/source/benchmarks.html)、[项目源码快照 90898823](https://github.com/automl/DACBench/tree/90898823d21afc7c3675b2488cfeb1f20df6e9c4) 和原始论文。随附的 dacbench_oracles.py 用 Python 标准库的有理数计算下列示例，未运行 DACBench 训练、神经网络或规划器。所有算例均为设计阶段的结果。

## 1. 先确定要检验的真值

如果将终点收益记为 $F$，还剩 $h$ 步，最优续策下的动作价值为 $Q_h^*(s,a)$。每一步应报告

$$
d_h(s,a)=\max_{b\in A(s)} Q_h^*(s,b)-Q_h^*(s,a).
$$

它同时解决了最优动作并列和不同错误代价悬殊的问题。若比较同一后续策略 $\pi$ 下的两种行动，应该改用 $Q_h^\pi$ 并注明 $\pi$。规划器看到的状态、合法动作和剩余预算必须与对照匹配。下列几种真值支持不同结论。

| 任务 | 可用的真值 | 选择建议 |
|---|---|---|
| Theory / LeadingOnes | 已知改进概率与期望求解时间最优动作。限定步数后，可由转移概率计算终点价值。 | 首选。状态依赖明显，局部优化足够。 |
| Function Approximation | 在函数和步号已知时，当步目标值已知。离散时选择最近的合法值。 | 低成本校验。固定可见实例时，当前输出不改变后续目标。 |
| Luby | 给定序列变体及索引，下一项已知。 | 校验时序、标签和评分。隐藏起点或重复规律会引入推断问题。 |
| ToySGD | 在自行验证的函数上可知道最低点。离散动作和短预算下可穷举最优序列。 | 使用经过验证的标量二次函数。默认配置有问题，详见第 4 节。 |
| Toy FastDownward | 旧版人工任务有参考序列。偏离这条序列后，须重新求解当前搜索状态。 | 暂缓。应先修复环境，再证明偏离路径后的标签有效。 |
| SGD-DL | 可测量一次训练和最终效果。逐步最优学习率未知。 | 真实任务补充。可做配对分支，估计有限候选在固定后续策略下的价值。 |
| CMA-ES | BBOB 函数的目标值和已知最优值可用于计算优化误差。 | 可用于外推，逐步最优步长或模块组合通常未知。 |
| DACBO | 有目标函数评价和参考优化器的表现。 | 可用于搜索策略外推。参考优化器的表现不保证最优。 |

七类现行任务见[官方总览](https://automl.github.io/DACBench/main/source/benchmarks.html)。FastDownward 另取自[旧版说明](https://dacbench.readthedocs.io/en/latest/source/benchmark_docs/fastdownward.html)。[内置策略注册表](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/policies/__init__.py)区分了最优策略和启发式策略。这里的任务分级另考虑了偏离参考路径后的有效性。

## 2. LeadingOnes 可以回答两个不同的问题

### 原生任务可检验状态依赖与规划需求的区别

令 $i$ 为当前开头连续 1 的个数。每步从 $n$ 个位置中无放回均匀翻转 $r$ 位，保留不差的候选。严格改进需要保留前 $i$ 位、翻转第一个零，另外 $r-1$ 位从后缀选择。因此

$$
p_i(r)=\frac{\binom{n-i-1}{r-1}}{\binom nr}.
$$

对标准随机后缀和只观察长度、当前得分的控制器，改进后的跳跃长度分布与 $r$ 无关。最大化 $p_i(r)$ 能最小化无截断的期望求解时间。这里的单步比较用期望得分增量。若将单步奖励只定义为每次扣一分，所有非终止动作的即时代价相同，不能检验这种差异。全动作集的一种最优选法是 $\lfloor n/(i+1)\rfloor$。有限动作集必须在合法 $r$ 内重新最大化，并接受所有并列最优动作。

| $n=50$，当前 $i$ | 0–3 | 4–7 | 8–13 | 14–24 | 25–49 |
|---|---:|---:|---:|---:|---:|
| 在默认五个半径中最优的 $r$ | 16 | 8 | 4 | 2 | 1 |

依据为 [Biedenkapp 等，GECCO 2022，第 3 节](https://arxiv.org/abs/2202.03259)、[配置](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/benchmarks/theory_benchmark.py#L23-L44)和[环境](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/theory.py#L411-L531)。默认离散动作是半径列表的下标。默认奖励为得分增量减评价次数，训练还有截断。初始评价计一次。若主指标为固定预算末的得分，请明确使用这个指标，别把累计默认奖励和论文的求解时间混用。不要将 optimal_r 或真实后缀作为控制器输入。

### Paper B 可增加一个能直接测量预测价值的变体

固定 $n=50,i=4$。提议器等概率给出半径 1 或 8。控制器决定是否支付一次成本 $g$。执行后观察精确得分并保留更优者。每个独立试次的未知后缀均匀随机。在这组简化条件下，执行前的期望毛收益恰好为

$$
u_r=2(1-2^{-(n-i)})p_i(r).
$$

两个半径分别约为 0.04000 和 0.16905。两种控制器都知道状态、成本和分布，一种可以读取本次提议的半径，另一种只能用条件平均。两者执行规则相同。知道本次提议的额外价值为

$$
D(g)=\mathbb E[(u_r-g)_+]-(\mathbb E[u_r]-g)_+.
$$

| 评价价格 $g$ | 看到半径的策略 | 只看状态的策略 | 每提议的额外期望净收益 |
|---:|---|---|---:|
| 0.02 | 全部执行 | 全部执行 | 0 |
| 0.10 | 只执行半径 8 | 全部执行 | 约 0.030 |
| 0.20 | 全部跳过 | 全部跳过 | 0 |

这给出可检验的预测。三个价格条件下，提议分布和预测精度都保持不变，只有价格落在两种期望收益之间时，读提议才有正的决策价值。可先验证同一预测器在新实例上的预测误差、动作改变和净收益，再加入近似预测器。这里用得分单位计价，不能直接和真实任务的噪声单位对比。此例只检验执行前的筛选，尚未涉及带噪保留、节约预算的再投资或最终闭环效果。

## 3. Paper C 的匹配对照可用 OneMax

OneMax 统计全串 1 的总数。保持 RLS、动作集、信息和终点指标一致。若有 $i$ 个 1，翻转 $r$ 位中有 $m$ 个零，则 $m$ 服从超几何分布，新的保留得分为 $i+\max(0,2m-r)$。两个任务都能用下式求逐步真值。

$$
V_0(i)=i,\qquad Q_h^*(i,r)=\sum_j P(j\mid i,r)V_{h-1}(j),\qquad V_h(i)=\max_r Q_h^*(i,r).
$$

[Buskulic 与 Doerr](https://arxiv.org/abs/1904.07818)研究了最大化单步期望增益和最小化期望求解时间的差异。以下用固定预算终点得分重新求解，数值由随附脚本得出。OneMax 是独立扩展。

| 长度与动作集 | 剩余步数 | LeadingOnes 中两种最优动作集合不相交的得分 | OneMax 中相应得分 |
|---|---:|---|---|
| 10，半径 1 至 10 | 2 | 无 | 4 |
| 20，半径 1 至 20 | 2 | 无 | 9 |
| 20，半径 1 至 20 | 10 | 无 | 8、9、10、11 |
| 50，半径 1、2、4、8、16 | 2、3、5、10、20、40 | 均无 | 均无 |

例如 $n=10,i=4,h=2$，单步策略选择翻 10 位，之后最优行动可达到期望终点得分 6.4000。若先翻 8 位，同样允许最优续策，可达到 6.5067。损失恰为 $8/75$。使用相同两种任务和不同动作集时，这种差异可能消失。

**如何报告。** 同时给出全状态表、自然轨迹实际到达这些状态的概率、按访问频率加权的价值损失和起点平均收益。已看过的参数仅用于开发和校验，另外预先固定新长度、动作集和预算做验证。在相同预算内比较调优静态规则、最优单步、学习的单步策略、前瞻策略和动态规划上限。比较学习算法时另行匹配可见信息与训练交互。这里的规划收益不能直接证明需要 trajectory RL。

## 4. ToySGD 的可行改造与一个精确分界

在所查版本的[默认实例表](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/instance_sets/toysgd/toysgd_default.csv)中，100 行均为 polynomial，且 $b$ 均非零。[函数实现](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/env_utils/toy_functions.py#L97-L116)使用 NumPy Polynomial([a,b])，它表示 $a+bx$，而 xmin 采用接近 $-b/(2a)$ 的公式。按 [NumPy 的系数约定](https://numpy.org/doc/stable/reference/generated/numpy.polynomial.polynomial.Polynomial.html)，该直线在实数域无有限最小值。[环境重置](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/toysgd.py#L87-L158)还将梯度与速度都设为零，因此第一次更新不移动参数。这个核查只针对所列版本。

建议使用标量 $f(x)=x^2/2$，初始化 $x_0=1,v_0=0$ 并计算真实初始梯度。固定动量 $\beta$，给每步两个合法学习率 0.25 和 0.75。按 ToySGD 的更新方式 $v_{t+1}=\beta v_t+\alpha_t x_t$、$x_{t+1}=x_t-v_{t+1}$ 迭代，比较两步后的损失。若调用原环境，还需要注意其动作采用常用对数编码。

$$
x_2=(1-\alpha_1)(1-\alpha_2)-\beta\alpha_1.
$$

第一步总是 0.75 更好。枚举四个序列并比较 $x_2^2/2$，在 $0\leq\beta\leq 1$ 内，最优首步在 $\beta=3/8$ 处从 0.75 变到 0.25，分界点两者并列。以 $\beta=0.6$ 为例，首步 0.75 后的最小终点损失是 0.034453125，首步 0.25 后是 0.000703125。这一分界只适用于给定的动作集、二次函数、两步预算与终点损失。改为累计负对数误差需要另算。

这是一个可解释的正对照。应通过改变曲率、动量、动作集和预算检查其适用范围。仅改变同一标量二次函数的非零初始位置会按比例缩放轨迹，无法检验策略对不同问题的泛化。

## 5. 为什么另外两项优先级低

**Toy FastDownward。** [Speck 等论文附录 B](https://arxiv.org/abs/2006.08246)给出了人工规划域的设计。[源码中的参考策略](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/policies/optimal_fd.py)按实例和当前步号读取 optimal.json，并未使用传入的搜索状态。要评价走错后的下一步，就要从实际搜索状态恢复并分别求解，或证明标签对同一步号的所有可达状态有效。当前[环境入口](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/__init__.py)和[基准入口](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/benchmarks/__init__.py)注释了相应导入，[测试](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/tests/benchmarks/test_fd_benchmark.py)也标为跳过。只做成功路径上的模仿准确率可作为较弱的检查。

**SGD-DL。** [官方说明](https://automl.github.io/DACBench/main/source/benchmark_docs/sgd.html)介绍了按 epoch 调学习率的任务。[源码](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/sgd.py#L185-L223)和[默认奖励实现](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/sgd.py#L280-L293)区分了验证误差与终点测试误差。若使用，建议固定训练检查点、优化器状态和未来数据顺序，分支尝试有限学习率，用验证集选择、独立数据做终点评估。分支只能估计这些候选在指定续策下的期望价值，无法据此宣称每一步的全局最优动作已知。

## 复算

执行 `python3 dacbench_oracles.py`。脚本先对长度 6 的所有比特串和所有合法翻位集合做穷举，检查两个任务的转移概率。之后计算固定预算下的终点得分和无截断求解时间，最后复算提议筛选和二次函数示例。无需安装 DACBench。
