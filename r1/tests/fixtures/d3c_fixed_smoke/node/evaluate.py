def evaluate(preds, labels):
    return sum(p == l for p, l in zip(preds, labels)) / len(labels)
