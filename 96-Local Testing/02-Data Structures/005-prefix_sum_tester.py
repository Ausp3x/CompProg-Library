#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _00_contest_runner import main

if __name__ == '__main__':
    raise SystemExit(main('005-prefix_sum', ['negative-size', 'oversize', 'negative-dimension', 'ragged-prefix', 'ragged-difference', 'prefix-negative', 'prefix-end', 'range-reversed', 'range-end', '2d-prefix', '2d-range', 'difference-negative', 'difference-end', 'difference-reversed', '2d-add-end', '2d-add-reversed',
                                         'arith-negative', 'arith-end', 'arith-reversed', 'product-negative', 'product-end', 'product-reversed',
                                         '3d-negative-dimension', '3d-oversize', '3d-difference-negative', '3d-difference-oversize', '3d-difference-flat-oversize',
                                         '3d-ragged-plane', '3d-ragged-row', '3d-prefix', '3d-range-reversed', '3d-range-end',
                                         '3d-add-reversed', '3d-add-end',
                                         'step-zero', 'step-class-end', 'step-class-past-end', 'difference-negative-size', 'step-class-negative', 'step-range-reversed', 'step-range-end', 'difference-max-size', '2d-difference-max-rows', '2d-difference-max-columns',
                                         'nd-negative-dimension', 'nd-difference-negative-dimension', 'nd-oversize', 'nd-oversize-ones', 'nd-difference-oversize',
                                         'nd-size-mismatch', 'nd-difference-size-mismatch', 'nd-prefix-arity', 'nd-prefix-negative', 'nd-prefix-end',
                                         'nd-range-arity', 'nd-range-negative', 'nd-range-reversed', 'nd-range-end', 'nd-range-after-empty', 'nd-add-arity', 'nd-add-negative', 'nd-add-reversed', 'nd-add-end', 'nd-add-after-empty',
                                         'rhombus-ragged', 'rhombus-radius', 'diagonal-ragged', 'diagonal-length', 'antidiagonal-length', 'border-radius',
                                         'triangle-ragged', 'triangle-radius', 'triangle-dx', 'triangle-dy', 'pyramid-radius', 'inverted-radius',
                                         'simple-ragged', 'simple-rhombus-radius', 'simple-triangle-radius', 'simple-triangle-dx', 'simple-triangle-dy', 'simple-pyramid-radius', 'simple-inverted-radius',
                                         'triangle-rhombus-radius', 'rhombus-max-columns', 'rhombus-rotated-size', 'diagonal-max-columns', 'simple-max-columns', 'except-self-max-size', 'push-full', 'product-push-full', 'poly-range-negative', 'poly-update-degree-negative', 'binomial-range-negative', 'binomial-range-reversed', 'binomial-degree-negative', 'binomial-integer', 'triangle-add-column-negative', 'periodic-2d-no-rows', 'periodic-2d-row-negative', 'periodic-2d-column-reversed',
                                         'except-range-negative', 'except-range-reversed', 'except-range-end', 'prefix-prod-negative', 'prefix-prod-end', 'online-add-read', 'online-arith-read', 'online-get-negative', 'online-get-end', 'poly-negative-size', 'poly-negative-degree', 'poly-degree-past', 'poly-range-end', 'poly-range-reversed', 'binomial-degree-past', 'binomial-range-end', 'triangle-add-negative-dimension', 'triangle-add-negative', 'triangle-add-radius', 'triangle-add-bottom', 'triangle-add-right', 'periodic-empty', 'periodic-negative', 'periodic-reversed', 'periodic-2d-empty', 'periodic-2d-negative', 'periodic-2d-reversed', 'subarray-negative', 'subarray-reversed', 'subarray-end', 'lite-triangle-ragged'], memory=2200))
