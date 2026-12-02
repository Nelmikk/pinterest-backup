from time import time
from types import NoneType
from urllib.parse import urlencode, urlparse, unquote, urlunparse, quote_plus, urlsplit, unquote_plus
import requests
import json
import re

from urls import urls


class API:
    def __init__(self,
                 timeout: float = 5, ) -> None:
        self.timeout = timeout if timeout > 0 else 5
        self.session = requests.session()
        self.session.headers.update({'User-Agent': "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                                                   "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"})
        self.session.cookies.update(other=self._cookies)
        self.username = self.boardname = None
        ...


    @property
    def _cookies(self, ) -> dict:
        """
        Генерирует и возвращает кукиз для сессии.
        :return:
        """
        _cookies = {}
        response = self.session.get(urls.BASE_URLS.base_url, timeout=self.timeout)
        if response.status_code == 200:
            _cookies = response.cookies.get_dict()
        # print(_cookies)
        return _cookies



    def get_board_id(self,
                     url: str, ) -> str | None:
        """
        Возвращает айди доски.
        :param url:
        :return:
        """
        self.username, self.boardname = self.parse_url(url)
        self.session.headers.update({"x-pinterest-pws-handler": f"www/{self.username}/{self.boardname}.js"})

        source_url = f'/{self.username}/{self.boardname}/'

        data = {
                    "options": {
                        "username": self.username,
                        "slug": self.boardname,
                        "field_set_key": "detailed",
                        "orbac_subject_id": ""
                    }
        }

        data = json.dumps(data)

        query = self.build_get_query(base_url=urls.BASE_URLS.board_resource, source_url=source_url, data=data)
        if not query:
            raise ValueError('Empty query.')
        response = self.session.get(query)

        if response.status_code == 200:
            for item in response.json()['resource_response']['data']:
                if re.sub(r"[^\w]", '', item['name']).casefold() == re.sub(r"[^\w]", '', unquote(self.boardname).casefold()):
                    return item['id']

            raise ValueError(f'No board named "{self.boardname}" created by user "{self.username}" was found.')
        raise ConnectionError('Bad connection status.')


    def board_content_generator(self,
                                url: str, ):
        board_id = self.get_board_id(url)

        source_url = f'/{self.username}/{self.boardname}/'
        bookmarks = None

        while bookmarks != ['-end-']:
            data = {
                "options": {
                    "board_id": board_id,
                    "board_url": source_url,
                    "currentFilter": -1,
                    "field_set_key": "react_grid_pin",
                    "filter_section_pins": 'true',
                    "sort": "default",
                    "layout": "default",
                    "page_size": 25,
                    "redux_normalize_feed": 'true',
                },
                "context": {},
            }
            if bookmarks is not None:
                data['options']['bookmarks'] = bookmarks
            data = json.dumps(data)

            query = self.build_get_query(base_url=urls.BASE_URLS.board_feed_resource, source_url=source_url, data=data)
            response = self.session.get(query, timeout=self.timeout)
            if response.status_code == 200:
                bookmarks = response.json()['resource']['options']['bookmarks']
            yield response.json()


    def get_mediafile(self, url: str, ) -> bytes | None:
        response = self.session.get(url)
        if response.status_code == 200:
            return response.content
        return None

    @staticmethod
    def parse_url(url: str, ) -> list[str]:
        """
        Парсит url и возвращает list[username, boardname].
        :param url:
        :return:
        """
        parsed = [i for i in urlparse(url).path.split(sep='/') if i]
        if len(parsed) != 2:
            raise ValueError(f'Invalid pinterest URL ({url}).')
        return parsed
        ...

    @staticmethod
    def boardname_from_url(url: str, ) -> str | None:
        """
        Парсит юрл и возрващает нормальное название доски.
        :param url:
        :return:
        """
        parsed = [i for i in urlparse(url).path.split(sep='/') if i]
        if len(parsed) != 2:
            raise ValueError(f'Invalid pinterest URL ({url}).')
        return unquote(parsed[-1])


    @staticmethod
    def build_get_query(base_url: str,
                        source_url: str,
                        data: str, ) -> str:
        """
        Создает get запрос специально под Pinterest.

        Parameters
        ----------
        base_url : str
            Один из Базовых юрл Pinterest из класса BASE_URLS в .urls/urls.py.
            
        source_url : str
            Один из параметров запроса - "/Имя пользователя/Название доски/".
            
        data : str
            Один из параметров запроса - дампнутый в стр словарь, в зависимости от запроса содержит разные параметры.
            
        Returns
        -------
        str
            Возвращает созданный url запрос.
            
        """
        query_parameters = {
            'source_url': source_url,
            'data': data,
            '_': str(int(time()*1000)),
        }
        return base_url + '?' + urlencode(query_parameters).replace('+', '%20')
