import doctest
import inspect
import math

import pytest

import testbed_utils
from testbed_utils import numutils
from testbed_utils.numutils import mean, median, mode, percentile, trimmed_mean


class TestMean:
    def test_several_numbers(self):
        assert mean([1, 2, 3, 4]) == 2.5

    def test_single_element(self):
        assert mean([7]) == 7

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="must not be empty"):
            mean([])


class TestMedian:
    def test_odd_length(self):
        assert median([3, 1, 2]) == 2

    def test_even_length_averages_middle(self):
        assert median([1, 2, 3, 4]) == 2.5

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="must not be empty"):
            median([])


class TestPercentile:
    def test_linear_interpolation(self):
        assert percentile([1, 2, 3, 4, 5], 90) == 4.6

    def test_range_edges(self):
        assert percentile([1, 2, 3, 4, 5], 0) == 1
        assert percentile([1, 2, 3, 4, 5], 100) == 5

    def test_downstream_values(self):
        assert percentile([10, 20, 30], 90) == 28
        assert percentile([42], 90) == 42

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="must not be empty"):
            percentile([], 50)

    def test_out_of_range_p_raises(self):
        with pytest.raises(ValueError, match="between 0 and 100"):
            percentile([1, 2, 3], 150)


class TestMode:
    def test_most_common_value(self):
        assert mode([1, 2, 2, 3]) == 2

    def test_tie_returns_smallest(self):
        assert mode([3, 1, 3, 1]) == 1

    def test_single_element(self):
        assert mode([7]) == 7

    def test_all_distinct_returns_minimum(self):
        assert mode([5, 3, 9]) == 3

    def test_accepts_iterable(self):
        assert mode(x for x in [4, 4, 1]) == 4

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="must not be empty"):
            mode([])


class TestTrimmedMean:
    def test_trims_both_ends(self):
        assert trimmed_mean([1, 2, 3, 4, 100], 0.2) == 3.0

    def test_zero_proportion_is_plain_mean(self):
        assert trimmed_mean([1, 2, 3], 0) == 2.0

    def test_cut_rounds_down(self):
        # 4 * 0.2 = 0.8 rounds down to 0: nothing is cut.
        assert trimmed_mean([1, 2, 3, 4], 0.2) == 2.5

    def test_unsorted_input_is_sorted_first(self):
        assert trimmed_mean([100, 3, 1, 4, 2], 0.2) == 3.0

    def test_cut_is_exact(self):
        # 100 * 0.29 is 28.999... in floats; the cut must still be 29.
        data = [0] * 29 + [1] * 42 + [1000] * 29
        assert trimmed_mean(data, 0.29) == 1.0

    def test_cut_is_exact_for_repeating_fractions(self):
        # str(1/3) is 0.333...3, just below 1/3: the cut must still be 1.
        assert trimmed_mean([1, 2, 100], 1 / 3) == 2.0
        assert trimmed_mean([-1000, 1, 2, 3, 4, 1000], 1 / 6) == 2.5

    def test_proportion_just_below_half_keeps_a_value(self):
        assert trimmed_mean([1, 2], 0.4999999999) == 1.5
        assert trimmed_mean([1, 2, 3, 4], 0.4999999999) == 2.5
        assert trimmed_mean(list(range(1000)), 0.4999999999) == 499.5
        assert trimmed_mean([1, 2], math.nextafter(0.5, 0)) == 1.5

    def test_cut_matches_whole_fraction_of_values(self):
        for n in range(1, 201):
            for k in range(0, (n + 1) // 2):
                data = list(range(n))
                expected = mean(data[k : n - k])
                assert trimmed_mean(data, k / n) == expected, (k, n)

    @pytest.mark.parametrize("proportion", [0.5, -0.1, 0.7])
    def test_out_of_range_proportion_raises(self, proportion):
        with pytest.raises(ValueError, match="below 0.5"):
            trimmed_mean([1, 2, 3], proportion)

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="must not be empty"):
            trimmed_mean([], 0.1)


class TestPackageExports:
    def test_root_import_and_all(self):
        from testbed_utils import mean as root_mean
        from testbed_utils import median as root_median
        from testbed_utils import percentile as root_percentile

        assert (root_mean, root_median, root_percentile) == (mean, median, percentile)
        for name in ("mean", "median", "percentile"):
            assert name in testbed_utils.__all__


def public_functions():
    return [
        obj
        for name, obj in vars(numutils).items()
        if not name.startswith("_")
        and inspect.isfunction(obj)
        and obj.__module__ == numutils.__name__
    ]


class TestDocstringExamples:
    def test_every_public_function_is_covered(self):
        assert {f.__name__ for f in public_functions()} == {
            "mean",
            "median",
            "percentile",
            "mode",
            "trimmed_mean",
        }

    def test_every_public_function_has_a_runnable_example(self):
        found = {
            test.name.rsplit(".", 1)[-1]: test
            for test in doctest.DocTestFinder().find(numutils)
        }
        for func in public_functions():
            test = found.get(func.__name__)
            assert test is not None, f"{func.__name__} has no docstring"
            assert test.examples, f"{func.__name__} docstring has no >>> example"

    def test_doctests_pass(self):
        results = doctest.testmod(numutils)
        assert results.attempted > 0
        assert results.failed == 0
