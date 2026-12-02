import requests
import m3u8
import os
import ffmpeg
from bs4 import BeautifulSoup
import json
import tempfile


current_dir = os.getcwd()


def start_parse(url: str,
                data_storage_dir: str | None = '', ):
    response = requests.get(
        url, params={
            "data": '{"options":{"board_id":"","board_url":"' + url + '":-1,"field_set_key":"react_grid_pin","filter_section_pins":true,"sort":"default","layout":"default","page_size":25,"redux_normalize_feed":true},"context":{}}'})
    soup = BeautifulSoup(response.text, 'lxml')
    pins = json.loads(soup.find_all('script', {'type': 'application/json'})[-1].text)
    print(len(pins['initialReduxState']['pins']))
    parse_json(pins, data_storage_dir)
    ...


def parse_json(pins: list | dict,
               data_storage: str | None = '', ):

    if data_storage:
        if data_storage.endswith('/'):
            data_storage = data_storage[:-1]
        if data_storage not in os.listdir(current_dir):
            os.mkdir(f'{current_dir}/{data_storage}')
        data_storage = data_storage + '/'


    if isinstance(pins, list):
        ...
        return

    for pin_id in pins['initialReduxState']['pins']:
        if pins['initialReduxState']['pins'][pin_id]['story_pin_data']:
            print(f'{pin_id} - story_pid_data')
            for page in pins['initialReduxState']['pins'][pin_id]['story_pin_data']['pages']:
                p = 0
                for block in page['blocks']:
                    if 'video' in block.keys():
                        video_url = block['video']['video_list']['V_HLSV3_MOBILE']['url']
                        print(video_url)
                        ext = '.' + video_url.split(sep='.')[-1]
                        if ext == '.m3u8':
                            download_video_m3u8(data_storage, pin_id, video_url, p)
                        else:
                            download_video_other(data_storage, pin_id, video_url, ext, p)

                    else:
                        image_url = block['image']['images']['originals']['url']
                        ext = '.' + image_url.split(sep='.')[-1]
                        print(image_url)
                        download_pic(data_storage, pin_id, image_url, ext, p)
                p += 1

        else:
            print(f'{pin_id} - direct')
            if not pins['initialReduxState']['pins'][pin_id]['videos']:  # Значит пикча
                image_url = pins['initialReduxState']['pins'][pin_id]['images']['orig']['url']
                ext = '.' + image_url.split(sep='.')[-1]
                print(image_url)
                download_pic(data_storage, pin_id, image_url, ext)
                ...
            else:
                video_url = pins['initialReduxState']['pins'][pin_id]['videos']['video_list']['V_720P']['url']
                ext = '.' + video_url.split(sep='.')[-1]
                print(video_url)
                download_video_other(data_storage, pin_id, video_url, ext)


def download_video_m3u8(data_storage: str,
                        pin_id: str,
                        video_url: str,
                        p: int | None = 0,):
    video_playlist = m3u8.load(video_url)
    audio_playlist = m3u8.load(video_playlist.media[0].absolute_uri)
    best_quality_video = m3u8.load(video_playlist.playlists[-1].absolute_uri)

    video_tmp = tempfile.NamedTemporaryFile(mode='w+b', suffix='.ts', delete=False)
    for segment in best_quality_video.segments:
        response = requests.get(segment.absolute_uri)
        video_tmp.write(response.content)

    audio_tmp = tempfile.NamedTemporaryFile(mode='w+b', suffix='.aac', delete=False)
    for segment in audio_playlist.segments:
        response = requests.get(segment.absolute_uri)
        audio_tmp.write(response.content)

    video = ffmpeg.input(video_tmp.name)
    audio = ffmpeg.input(audio_tmp.name)

    output = ffmpeg.output(
        video['v'],
        audio['a'],
        f'{data_storage}{pin_id}_{p}.mp4',
        c='copy')
    ffmpeg.run(output, quiet=True, overwrite_output=True)

    video_tmp.close()
    audio_tmp.close()
    os.unlink(video_tmp.name)
    os.unlink(audio_tmp.name)



def download_video_other(data_storage:str,
                         pin_id: str,
                         video_url: str,
                         ext: str,
                         p: int | None = 0,):
    response = requests.get(video_url)
    if response.status_code == 200:
        with open(fr'{data_storage}{pin_id}_{p}{ext}', 'wb') as f:
            f.write(response.content)


def download_pic(data_storage:str,
                 pin_id: str,
                 image_url: str,
                 ext: str,
                 p: int | None = 0,):
    response = requests.get(image_url)
    with open(fr'{data_storage}{pin_id}_{p}{ext}', 'wb') as f:
        f.write(response.content)

    # for pin_id in pins['initialReduxState']['pins']:
    #     if not pins['initialReduxState']['pins'][pin_id]['videos']:  # Значит пикча
    #         image_url = pins['initialReduxState']['pins'][pin_id]['images']['orig']['url']
    #         print(image_url)
    #         response = requests.get(image_url)
    #         if response.status_code != 200:
    #             print(f'err accessing image - {pin_id}')
    #         else:
    #             ext = image_url.split(sep='.')[-1]
    #             with open(f'{data_storage}{pin_id}.{ext}', 'wb') as f:
    #                 f.write(response.content)
    #         ...
    #     else:
    #         video_url = pins['initialReduxState']['pins'][pin_id]['videos']['video_list']['V_720P']['url']
    #         response = requests.get(video_url)
    #         print(video_url)
    #         if response.status_code != 200:
    #             print(f'err accessing video - {pin_id}')
    #         else:
    #             ext = video_url.split(sep='.')[-1]
    #             with open(f'{data_storage}{pin_id}.{ext}', 'wb') as f:
    #                 f.write(response.content)
    #         return
    ...


def create_json_tree(item: dict, var: str,):
    def func(item: dict, var: str):
        if item.keys():
            for key in item.keys():
                print(f'{var} -> {key}\n')
                if isinstance(item[key], dict):
                    func(item[key], f'{var} -> {key}')



def temp_func():
    import json
    from bs4 import BeautifulSoup
    import requests

    response = requests.get(
        'https://ru.pinterest.com/cherrygalore/%D1%82%D0%B5%D1%85%D0%BD%D0%B8%D0%BA%D0%B0-%D0%B8%D1%82%D0%B4/')
    soup = BeautifulSoup(response.text, 'lxml')
    pins = json.loads(soup.find_all('script', {'type': 'application/json'})[-1].text)
    print(len(pins['initialReduxState']['pins']))


