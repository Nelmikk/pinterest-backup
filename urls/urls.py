class BASE_URLS:
    base_url = 'https://ru.pinterest.com'
    """Базовый юрл Pinterest"""
    
    board_resource = f'{base_url}/resource/BoardsResource/get/'
    """Для получения board_id"""
    
    board_feed_resource = f'{base_url}/resource/BoardFeedResource/get/'
    """Для картинок/видосиков"""