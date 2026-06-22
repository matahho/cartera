import pytest
from model_bakery import baker

from securities.industry_cache import IndustryRepository


@pytest.fixture(autouse=True)
def clear_industry_repo():
    IndustryRepository._instances = {}


@pytest.fixture
def industries():
    industry_choice_sample = (
        ('98', 'گروه اوراق غيرفعال'),
        ('1', 'زراعت و خدمات وابسته'),
        ('14', 'استخراج سایر معادن'),
        ('90', 'فعاليت هاي هنري، سرگرمي و خلاقانه'),
        ('33', 'ابزارپزشکی، اپتیکی و اندازه‌گیری'),
    )
    return [
        baker.make(
            'securities.industry',
            industry_code=industry[0],
            name=industry[1],
        )
        for industry in industry_choice_sample
    ]
