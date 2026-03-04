from .get_census import get_acs_il_counties, get_il_county_names
from .get_hmda import get_hmda_il, get_lenders


def main():
    get_acs_il_counties()
    get_il_county_names()
    get_hmda_il()
    get_lenders()


if __name__ == "__main__":
    main()