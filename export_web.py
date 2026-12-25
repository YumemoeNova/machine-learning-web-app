"""Export the two trained ONNX graphs into compact browser assets for docs/model.js."""
import json
from pathlib import Path

import numpy as np
import onnx
from onnx import helper, numpy_helper

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "docs"


def export_cnn():
    graph = onnx.load(ROOT / "models/mnist.onnx").graph
    ops = ["Conv", "Relu", "Conv", "Relu", "MaxPool"] * 3 + ["Flatten", "Gemm", "Relu", "Gemm"]
    assert [node.op_type for node in graph.node] == ops
    tensors = {t.name: numpy_helper.to_array(t) for t in graph.initializer}
    params = [tensors[k] for node in graph.node for k in node.input[1:]]
    assert [p.shape[0] for p in params[::2]] == [24, 24, 48, 48, 80, 80, 128, 10]
    (WEB / "digits.bin").write_bytes(b"".join(p.astype("<f4").tobytes() for p in params))


def export_forest():
    node, = onnx.load(ROOT / "models/ufo.onnx").graph.node
    attrs = {a.name: helper.get_attribute_value(a) for a in node.attribute}
    assert attrs["classlabels_strings"] == [b"au", b"ca", b"de", b"gb", b"us"]
    assert set(attrs["nodes_modes"]) == {b"BRANCH_LEQ", b"LEAF"}
    assert attrs["post_transform"] == b"NONE"
    index = {(tree, node): i for i, (tree, node) in enumerate(
        zip(attrs["nodes_treeids"], attrs["nodes_nodeids"], strict=True))}
    roots = [i for (tree, node), i in index.items() if node == 0]
    nodes = []
    for i, tree in enumerate(attrs["nodes_treeids"]):
        if attrs["nodes_modes"][i] == b"LEAF":
            nodes.append([0.] * 5)
        else:
            nodes.append([attrs["nodes_featureids"][i], attrs["nodes_values"][i],
                          index[tree, attrs["nodes_truenodeids"][i]],
                          index[tree, attrs["nodes_falsenodeids"][i]]])
    # Leaf weights already include the ensemble's normalization.
    for tree, leaf, label, weight in zip(*(attrs["class_" + k] for k in
            ("treeids", "nodeids", "ids", "weights")), strict=True):
        nodes[index[tree, leaf]][label] += weight
    (WEB / "forest.json").write_text(json.dumps({"roots": roots, "nodes": nodes},
                                               separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    WEB.mkdir(exist_ok=True)
    export_cnn()
    export_forest()
