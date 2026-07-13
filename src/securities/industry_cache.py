from core.singleton import SingletonMetaClass
from securities.models.industry import Industry
from xtra.ttl_cache import ttl_cache


class IndustryRepository(metaclass=SingletonMetaClass):
    @ttl_cache(ttl_in_seconds=60 * 60 * 4, max_size=1)
    def get_industry_map(self):
        industries = Industry.objects.all().values('industry_code', 'name')
        industry_name_map = {item['industry_code']: item['name'] for item in industries}
        return industry_name_map

    def get_name(self, industry_code: str) -> str:
        industry_name_map = self.get_industry_map()
        return industry_name_map.get(industry_code, 'سایر')
