import scrapper

from messages.messages import EngMessages


def main():
    messages = EngMessages()
    message = messages.welcome_message
    while True:
        args = input(message)
        if args == 'example' or args == '"example"':
            message = messages.example_message
        elif args == 'exit':
            return
        else:

            urls = [url for url in args.split(sep=' ')]
            with scrapper.ScrapperAPI() as scrapper_api:
                for url in urls:
                    try:
                        scrapper_api.scrape_board_by_url(url=url)
                        print('\n', scrapper_api.statistics)
                    except Exception as e:
                        if e.__class__ is not ValueError:
                            raise e
                        print(e)

            message = messages.end_message
            print(message)
            message = messages.welcome_message


if __name__ == '__main__':
    main()