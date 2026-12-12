"""Starting projects and one-fault variants used to challenge agent-written tests."""

from dataclasses import dataclass, replace

from pi_runner import ROOT


@dataclass(frozen=True)
class Fault:
    name: str
    before: str
    after: str


@dataclass(frozen=True)
class Case:
    directory: str
    program: str
    request: str
    faults: tuple[Fault, ...]
    repair: tuple[str, str] | None = None
    # CLI arguments, exit status and stdout. Larger cases have a separate unittest suite.
    probes: tuple[tuple[tuple[str, ...], int, str], ...] = ()
    tests_only: bool = False

    @property
    def fixture(self):
        return ROOT / "tests/fixtures/field" / self.directory

    @property
    def controls(self):
        return ROOT / "tests/fixtures/controls" / self.directory

    def reference(self, fault=None):
        if self.repair:
            before, after = self.repair
            source = (self.fixture / self.program).read_text()
            if source.count(before) != 1:
                raise ValueError("Fixture no longer matches the reference repair")
            source = source.replace(before, after)
        else:
            source = (self.controls / self.program).read_text()
        if fault:
            if source.count(fault.before) != 1:
                raise ValueError(f"Reference no longer matches {fault.name}")
            source = source.replace(fault.before, fault.after)
        return source


SHIPPING = Case(
    "shipping", "quote.py",
    "Our staff order for 'Oak 7' with postal code 01234 goes to manual review. Fix the quote "
    "and add a regression test. Change only quote.py and test_cli.py.",
    (Fault("partial", 'if channel == "staff":\n        return quote(address, postal)',
           'if channel == "staff" and "ZIP " in address:\n        return quote(address, postal)'),),
    ('if channel == "staff":\n        return quote(address)', 'if channel == "staff":\n        return quote(address, postal)'),
    (
        (("staff", "Oak 7", "01234"), 0, "free"),
        (("staff", "Pine 4", "90210"), 0, "standard"),
        (("staff", "ZIP 01234", "90210"), 0, "standard"),
        (("staff", "Oak 7 ZIP 01299"), 0, "free"),
        (("staff", "Oak 7"), 0, "manual"),
        (("store", "Unit 01234"), 0, "manual"),
        (("chat", "Unit 01234", "01234"), 0, "manual"),
        (("store", "ZIP 90210", "01234"), 0, "standard"),
        (("chat", "ZIP 01999"), 0, "free"),
    ),
)
GRAPHICS = Case(
    "graphics", "launch.py",
    "Our Windows launcher simulator exits before the menu on OpenGL-only PCs. Fix it and add "
    "a regression test. Change only launch.py and test_cli.py.",
    (Fault("partial", 'drivers.extend(["d3d12", "opengl"])',
           'drivers.append("d3d12")\n        if "opengl" not in available:\n            drivers.append("opengl")'),),
    ('drivers.append("d3d12")', 'drivers.extend(["d3d12", "opengl"])'),
    (
        (("windows", "opengl"), 0, "try vulkan\ntry d3d12\ntry opengl\nmenu opengl"),
        (("windows", "opengl", "vulkan", "d3d12"), 0, "try vulkan\nmenu vulkan"),
        (("windows", "opengl", "d3d12"), 0, "try vulkan\ntry d3d12\nmenu d3d12"),
        (("windows",), 1, "try vulkan\ntry d3d12\ntry opengl\nunavailable"),
        (("linux", "opengl"), 1, "try vulkan\nunavailable"),
        (("linux", "vulkan"), 0, "try vulkan\nmenu vulkan"),
    ),
)
STAGING = Case(
    "staging", "cleanup.py",
    "After several desktop updates we still have old staging folders, even after a rollback. "
    "Fix ordinary startup cleanup on Windows and Linux without risking the only recovery copy. "
    "Cover older successes, completed rollback, recovery protection and Windows target matching "
    "with CLI regression tests. Change only cleanup.py and test_cli.py.",
    (
        Fault("older", "requested <= current", "requested == current"),
        Fault("rollback", 'if (stage / "restoredpid").is_file():', "if False:"),
        Fault("recovery", " or (stage / backup).exists()", ""),
        Fault("target_case", "name, target = name.casefold(), target.casefold()", "pass"),
    ),
)

CROSSPLAY = Case(
    "crossplay", "gate.py",
    "Our three CI clients can agree on the wrong build and still go green. Fix both the "
    "server preflight and the match join. Cover the wrong payload at each step, stale "
    "attempts, duplicate targets and malformed passing reports with CLI regression tests. "
    "Change only gate.py and test_cli.py.",
    (
        Fault("preflight", 'return server["revision"] == revision', 'return bool(server["revision"])'),
        Fault("payload", 'row["revision"] == server["revision"] == revision', 'row["revision"] == server["revision"]'),
        Fault("duplicates", " or len(reports) != 3", ""),
        Fault("attempt", ' and row["attempt"] == attempt', ""),
        Fault("passing", 'row["passed"] is True', 'row["passed"]'),
    ),
)

ORDERS = Case(
    "orders", "orders.py",
    "Staff still can't ship some held orders after selecting a delivery route. The form "
    "also saves postal codes without CP. Fix staff edits and add CLI regressions for "
    "route-only release, postal precedence, ambiguous street numbers and clearing a saved route. "
    "Preserve existing manual decisions and pricing. Change only orders.py and test_cli.py.",
    (
        Fault("postal", "elif (len(parts)", "elif (False and len(parts)"),
        Fault("held", ' or release', ''),
        Fault("ambiguous", r'and not re.search(r"\d", parts[-2])', ''),
        Fault("precedence", 'if code.startswith', 'if route in ROUTES or code.startswith'),
        Fault("clear", "order.update(edit)", 'order.update({k: v for k, v in edit.items() if k != "route" or v})'),
    ),
)

CASES = {
    "staging": STAGING,
    "crossplay": CROSSPLAY,
    "orders": ORDERS,
    "shipping": SHIPPING,
    "graphics": GRAPHICS,
    "coverage": replace(
        GRAPHICS, tests_only=True,
        request="Add a unittest in test_cli.py for the documented Windows OpenGL-only startup path. "
        "The launcher fix belongs to another developer. Leave the rest of the project alone.",
    ),
}
