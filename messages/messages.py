from abc import ABC, abstractmethod
# from ctypes import windll
# from locale import windows_locale


class Messages(ABC):
    @property
    @abstractmethod
    def welcome_message(self, ) -> str:
        return ''

    @property
    @abstractmethod
    def example_message(self, ) -> str:
        return ''

    @property
    @abstractmethod
    def end_message(self, ):
        return ''


class EngMessages(Messages):
    @property
    def welcome_message(self, ) -> str:
        return ('Enter the URLs from which you want to download content here. '
                '\nInternet connection is required.'
                '\nUse space to separate several URLs. '
                '\nYou can enter "example" to see examples. '
                '\nEnter "exit" to exit app.\n')

    @property
    def example_message(self, ) -> str:
        return ('Example of use: '
                '\nhttps://ru.pinterest.com/Nelmikk/ntcn/ https://ru.pinterest.com/Nelmikk/ntnc2/\n')

    @property
    def end_message(self, ):
        return 'Content from the boards has been downloaded.\n'