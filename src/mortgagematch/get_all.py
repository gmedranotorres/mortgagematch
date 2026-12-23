from . import metrics, processed
from .get_census import get_acs_il_counties, get_il_county_names
from .get_hmda import get_hmda_il, get_lenders


def main():
    # download the raw data
    get_acs_il_counties()
    get_il_county_names()
    get_hmda_il()
    get_lenders()
    # build the merged dataset and the summary tables used by the app
    processed.main()
    metrics.main()


if __name__ == "__main__":
    main()