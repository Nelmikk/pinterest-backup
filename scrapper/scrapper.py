import m3u8
import os
import tempfile
import time
from pathlib import Path

import api
import converter
from .file_info import FILE_INFO


class ScrapperAPI:
    def __init__(self, ):
        self.api = api.API()
        self.converter = converter.Converter()
        self.download_dir = ''
        self._elements_q = self._pic_q = self._video_q\
            = self.videos_without_audio_q = self._error_q\
            = self._unhandled_format_q = 0
        self.start_time = time.perf_counter()

    def __enter__(self, ):
        return self

    def __exit__(self,
                 exc_type,
                 exc_val,
                 exc_tb, ):
        self.close()


    def scrape_board_by_url(self,
                            url: str,
                            download_dir: str | None = None, ) -> None:
        self._reset_statistic()
        if not download_dir:
            self._initialize_dir(url=url)

        files_info = self._scrape_for_urls(url=url)
        print(f'Files found for donwload: {len(files_info)}\n')
        downloaded_counter = 1
        for file_info in files_info:
            print(f'\r{downloaded_counter}/{len(files_info)}', end='', flush=True)
            self._download_file(file_info)
            downloaded_counter += 1


    def _initialize_dir(self, url: str, ) -> None:
        """
        Создает папки для скачивания.
        :param url:
        :return:
        """
        boardname = self.api.boardname_from_url(url)
        if not Path(Path.cwd()._str + '/download_dir').exists():
            Path(Path.cwd()._str + '/download_dir').mkdir()
        if not Path(Path.cwd()._str + f'/download_dir/{boardname}').exists():
            Path(Path.cwd()._str + f'/download_dir/{boardname}').mkdir()
        self.download_dir = Path.cwd()._str + f'/download_dir/{boardname}'
        print(f'\n\nThe content of board will be downloaded into following directory: {Path.cwd()._str}/download_dir/{boardname}\n')


    def close(self, ) -> None:
        """
        Закрывает сессию в апи.
        :return:
        """
        self.api.session.close()


    def _reset_statistic(self, ) -> None:
        """
        Статистика ресетится каждый вызов self.scrape_for_urls.
        :return:
        """
        self._elements_q = self._pic_q = self._video_q = self.videos_without_audio_q = self._error_q = self._unhandled_format_q = 0
        self.start_time = time.perf_counter()

    @property
    def statistics(self, ) -> dict:
        """
        Возвращает зафиксированную статистику по скачиваниям.
        :return:
        """
        return {'all_elements': self._elements_q,
                'download_success':
                    {
                        'images': self._pic_q,
                        'videos': self._video_q,
                        'videos_without_audio': self.videos_without_audio_q,
                        'unhandled_format': self._unhandled_format_q,
                },
                'download_errors': self._error_q,
                'time_passed': time.perf_counter() - self.start_time,
                }


    def _scrape_for_urls(self,
                        url: str, ) -> list[FILE_INFO]:
        """
        Возвращает ссылки на все элементы на доске.
        :param url:
        :return:
        """
        files_info = []
        self._reset_statistic()
        for content in self.api.board_content_generator(url):
            for data in content['resource_response']['data']:
                file_info = FILE_INFO()
                if 'node_id' in data.keys():
                    if data['videos']:
                        file_info.urls = [i['url'] for i in sorted(data['videos']['video_list'].values(),
                                                                   key=self._width_multiply_height,
                                                                   reverse=True)]
                        file_info.pin_id = data['id']
                        files_info.append(file_info)
                    elif data['story_pin_data']:
                        if 'video' in data['story_pin_data']['pages'][0]['blocks'][0].keys():
                            file_info.urls = [i['url'] for i in
                                         sorted(data['story_pin_data']['pages'][0]['blocks'][0]['video']['video_list'].values(),
                                                key=self._width_multiply_height,
                                                reverse=True)]
                            file_info.pin_id = data['id']
                            files_info.append(file_info)
                        elif 'image' in data['story_pin_data']['pages'][0]['blocks'][0].keys():
                            file_info.urls = [i['url'] for i in
                                              sorted(data['story_pin_data']['pages'][0]['blocks'][0]['image']['images'].values(),
                                                     key=self._width_multiply_height,
                                                     reverse=True)]
                            file_info.pin_id = data['id']

                            files_info.append(file_info)
                    else:
                        file_info.urls = [i['url'] for i in
                                          sorted(data["images"].values(),
                                                 key=self._width_multiply_height,
                                                 reverse=True)]
                        file_info.pin_id = data['id']

                        files_info.append(file_info)
        return files_info


    def _download_file(self,
                       file_info: FILE_INFO, ) -> None:
        """
        Скачивает файл и сохраняет его в определенном расширении:
            для картинок - изначальное,
            для видео - mp4.
        :param file_info:
        :return:
        """
        if not isinstance(file_info, FILE_INFO):
            raise TypeError('file_info must be type of File_info.')

        # print(file_info.__dict__)
        self._elements_q += 1
        for url in file_info.urls:
            try:
                if url.endswith('.m3u8'):
                    video_playlist = m3u8.load(url)

                    ### Не у всех видосов есть звук, ниже проверка
                    audio_playlist = m3u8.load(video_playlist.media[0].absolute_uri) if video_playlist.media else None

                    best_quality_video = m3u8.load(video_playlist.playlists[-1].absolute_uri)

                    tmp_video_file = tempfile.NamedTemporaryFile(mode='w+b', suffix='.ts', delete=False)
                    for segment in best_quality_video.segments:
                        response = self.api.get_mediafile(segment.absolute_uri)
                        if response:
                            tmp_video_file.write(response)

                    if audio_playlist:
                        tmp_audio_file = tempfile.NamedTemporaryFile(mode='w+b', suffix='.aac', delete=False)
                        for segment in audio_playlist.segments:
                            response = self.api.get_mediafile(segment.absolute_uri)
                            if response:
                                tmp_audio_file.write(response)
                    else:
                        tmp_audio_file = None

                    self.converter.convert_to_mp4(tmp_video_file=tmp_video_file,
                                                  tmp_audio_file=tmp_audio_file,
                                                  file_name=file_info.pin_id,
                                                  path_to_file=self.download_dir)

                    if tmp_audio_file:
                        tmp_audio_file.close()
                        os.unlink(tmp_audio_file.name)

                    tmp_video_file.close()
                    os.unlink(tmp_video_file.name)

                    if not tmp_audio_file:
                        self.videos_without_audio_q += 1
                    self._video_q += 1
                    break
                    ...
                elif url.endswith('.png'):
                    response = self.api.get_mediafile(url)
                    if response:
                        self.converter.convert_to_png(pic=response,
                                                      file_name=file_info.pin_id,
                                                      path_to_file=self.download_dir)
                        self._pic_q += 1
                        break
                    ...
                elif url.endswith('.jpg'):
                    response = self.api.get_mediafile(url)
                    if response:
                        self.converter.convert_to_jpg(pic=response,
                                                      file_name=file_info.pin_id,
                                                      path_to_file=self.download_dir)
                        self._pic_q += 1
                        break
                    ...
                else:
                    # print(f'File has unhandled extension - "{url}".')
                    ext = url.split(sep='.')[-1]
                    response = self.api.get_mediafile(url)
                    try:
                        if response:
                            self.converter.convert_to_other(file=response,
                                                            file_name=file_info.pin_id,
                                                            ext=ext,
                                                            path_to_file=self.download_dir)
                            self._unhandled_format_q += 1
                            break

                    except BaseException as e:
                        print(f'--- Error during downloading unhandled format "{url}" \n - {e}')
            except BaseException as e:
                self._error_q += 1
                print(f'--- Error during downloading file "{url}" \n - {e}')


    @staticmethod
    def _width_multiply_height(item: dict, ) -> int:
        """
        :param item:
        :return:
        """
        return item['width']*item['height']