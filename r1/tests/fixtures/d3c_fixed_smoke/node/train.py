"""Fixed synthetic trainer for the D.3c code-diff smoke fixture."""
import os

MODE = "ok"
LEARNING_RATE = 0.1


def main():
    steps = int(os.environ.get("AR_BUDGET_VALUE", "5"))
    for step in range(1, steps + 1):
        print(f"step {step} loss: {1.0 / (step * LEARNING_RATE * 10)}")
    print(f"val_accuracy: {0.5 + LEARNING_RATE:.4f}")
    print("test_accuracy: 0.4242")


if __name__ == "__main__":
    main()
