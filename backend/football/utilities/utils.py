import random
import string
from typing import List
import datetime

from clubs.models import SeasonFixture


def start_season_year():
    start_year = datetime.datetime.date(datetime.datetime.now())
    end_year = datetime.date(start_year.year+1, start_year.month, start_year.day)
    return {"start_year": start_year.year, "end_year": end_year.year}



def increase_season_year(prev_season_year: int):
    start_year = prev_season_year
    end_year = start_year+1
    return {"start_year": start_year, "end_year": end_year}    



def season_year():
    season = start_season_year()
    try:
        if SeasonFixture.objects.all().exists():
            qs = SeasonFixture.objects.latest("end")
            return {"start": qs.start, "end": qs.end}
        return {"start": season["start_year"], "end": season["end_year"]}
    except Exception:
        return {"start": season["start_year"], "end": season["end_year"]}

    

def watch_token(letters_count: int = 10, digits_count: int = 10) -> str:
    """
        NOTE:
            watch_token() generates a alphanumeric string.

        @params
            letters_count - default(10)
            digits_count - default(10)

        @return
            watch token: str
    """
    letters: str = ''.join((random.choice(string.ascii_letters) for i in range(letters_count)))
    digits: str = ''.join((random.choice(string.digits) for i in range(digits_count)))

    # Convert resultant string to list and shuffle it to mix letters and digits
    sample_list: List = list(letters + digits)
    random.shuffle(sample_list)
    # convert list to string
    final_string: str = ''.join(sample_list)
    return final_string