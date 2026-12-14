"""canary: decide whether a new release or process setting is worse than the current one."""
from .analyze import MetricReport, analyze, holm
from .sequential import SequentialSignTest

__all__ = ["MetricReport", "SequentialSignTest", "analyze", "holm"]
