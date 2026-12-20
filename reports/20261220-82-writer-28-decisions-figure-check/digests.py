"""local/20261220-82: verify the six released-input digests in the evidence map and dump the M1 sources."""
import hashlib
import subprocess

REV = 'cab4229075c657d6e36bf667f25e11609cf2c22b'
EXPECT = {
    'reports/20261217-l1-m1-reading/SCIENCE_RULING.md': 'aaa0c127dd94556372d0b8fdb43024d7aa44030790fee77bae6aacd798d8377a',
    'reports/20261217-l1-m1-reading/RECORD.md': '79ff7edb7f96925c0d947262458bb1247f9603ead0c3584c1f89f00628c00b13',
    'reports/20261217-l1-m1-reading/recompute-output.txt': '3b1755d46dde9ff118b22f4d5bca8eca8f1df40f6bfcdde9bf1c7c217a7f233a',
    'reports/20261216-m1-d3mini-acceptance.md': '58c04219c15e18615836f332f77da67173b0ef829611631ec5b8ead2ba1aa9a1',
    'reports/20261216-m1-four-models-acceptance.md': '51c5f9a74815f18ceb787ba70adcb7c5f051d5ad6b4ba6f6c392ff9512f99e14',
    'reports/20261216-m1-utility-check/CHECK.md': 'fd88b9c8a0ff2b08f857992287ed571666d0f219b2fcd8399ee0ac00968b3d07',
}
for path, want in EXPECT.items():
    blob = subprocess.run(['git', 'show', f'{REV}:{path}'], capture_output=True, check=True).stdout
    got = hashlib.sha256(blob).hexdigest()
    print('OK ' if got == want else 'MISMATCH', path, got)
    # also: does the same file at coord/coordinator tip differ?
    tip = subprocess.run(['git', 'show', f'origin/coord/coordinator:{path}'], capture_output=True).stdout
    print('   same at coord tip:', hashlib.sha256(tip).hexdigest() == got)
