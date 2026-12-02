"""Execute the firmware's phase3 try/finally and exhaustion check, without an MCU."""
import ast
from pathlib import Path


def extract(path):
    tree = ast.parse(Path(path).read_text())
    matches = []
    for node in ast.walk(tree):
        for value in vars(node).values():
            if not isinstance(value, list):
                continue
            for index, child in enumerate(value):
                if (isinstance(child, ast.Try) and child.body
                        and ast.unparse(child.body[0]) == "duty = 0.8"):
                    matches.append((child, value[index + 1]))
    if len(matches) != 1:
        raise ValueError(f"Expected one phase3 block, got {len(matches)}")
    block, exhausted = matches[0]
    if not isinstance(exhausted, ast.If) or ast.unparse(exhausted.test) != "extruded == False":
        raise ValueError("Phase3 exhaustion check changed")
    constants = [node for node in tree.body if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "FEED_ERR_MOVE_EXTRUDE"
                         for t in node.targets)]
    if len(constants) != 1:
        raise ValueError("Missing firmware error constant")
    wrapper = ast.parse("def run(self, filament_soft=False, ch=0, motor_dir=-1, inductance_coil=None):\n    extruded = False\n    return extruded\n")
    wrapper.body[0].body[1:1] = [block, exhausted]
    module = ast.Module(body=[ast.Import(names=[ast.alias(name="logging")]),
                              constants[0], wrapper.body[0]], type_ignores=[])
    return ast.unparse(ast.fix_missing_locations(module)) + "\n"


def load(path):
    namespace = {}
    exec(compile(extract(path), str(path), "exec"), namespace)
    return namespace["run"]
