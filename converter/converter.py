import m3u8
import os
import ffmpeg
import tempfile


class Converter:
    @staticmethod
    def convert_to_mp4(tmp_video_file: tempfile._TemporaryFileWrapper,
                       tmp_audio_file: tempfile._TemporaryFileWrapper | None,
                       file_name: str,
                       path_to_file: str = '', ) -> None:
        
        """
        Соединяет два файла .ts и .aac (видео и звук соответственно) в один mp4 файл.

        Parameters
        ----------
        tmp_video_file : tempfile._TemporaryFileWrapper
            Временный файл с видео.

        tmp_audio_file : tempfile._TemporaryFileWrapper | None
            Временный файл с аудио.

        file_name : str
            Наименование получаемого файла.

        path_to_file : str, optional
            Путь к файлу, по умолчанию ''.
        """
        video = ffmpeg.input(tmp_video_file.name)

        if tmp_audio_file:
            audio = ffmpeg.input(tmp_audio_file.name)
            output = ffmpeg.output(
                video['v'],
                audio['a'],
                f'{path_to_file}/{file_name}.mp4',
                c='copy')
        else:
            output = ffmpeg.output(
                video['v'],
                f'{path_to_file}/{file_name}.mp4',
                c='copy')

        ffmpeg.run(output, quiet=True, overwrite_output=True)
        ...


    @staticmethod
    def convert_to_png(pic: bytes,
                       file_name: str,
                       path_to_file: str = '', ) -> None:
        """
        Сохраняет картинку в формате png.

        Parameters
        ----------
        pic : bytes
            Байты картинки.

        file_name : str
            Наименование получаемого файла.
            
        path_to_file : str, optional
            Путь к файлу, по умолчанию ''.
        """
        with open(f'{path_to_file}/{file_name}.png', 'wb') as f:
            f.write(pic)
        ...


    @staticmethod
    def convert_to_jpg(pic: bytes,
                       file_name: str,
                       path_to_file: str = '', ) -> None:
        """
        Сохраняет картинку в формате png.

        Parameters
        ----------
        pic : bytes
            Байты картинки.

        file_name : str
            Наименование получаемого файла.
            
        path_to_file : str, optional
            Путь к файлу, по умолчанию ''.
        """
        with open(f'{path_to_file}/{file_name}.jpg', 'wb') as f:
            f.write(pic)
        ...


    @staticmethod
    def convert_to_other(file: bytes,
                         file_name: str,
                         ext: str,
                         path_to_file: str = '') -> None:
        """
        Сохраняет файл в неопределенном формате.

        Parameters
        ----------
        file : bytes
            Байты файла.

        file_name : str
            Наименование получаемого файла.

        ext : str
            Расширение получаемого файла.

        path_to_file : str, optional
            Путь к файлу, по умолчанию ''.
        """
        if ext[0] != '.':
            ext = '.' + ext
        with open(f'{path_to_file}/{file_name}{ext}', 'wb') as f:
            f.write(file)