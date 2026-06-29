import os
import re
import logging
from importlib import import_module

log = logging.getLogger('suse_notify')

notify_modules = []

def init():
    log.info("Initializing notifications")
    for module in os.listdir(os.path.dirname(__file__)):
        if module == '__init__.py' or module[-3:] != '.py' or module == '__pycache__':
            continue
        notification_module = f'suse_notify.notifications.{module[:-3]}'
        log.info(f"Loading module {notification_module}")
        import_module(notification_module)

def amqp_subscribe(topic):
    topic_re = topic.replace('.', '\\.')
    topic_re = topic_re.replace('*', '[^.]+')
    topic_re = topic_re.replace('\\.#', '.*')
    topic_re = topic_re.replace('#\\.', '.*')
    topic_re = topic_re.replace('$', '\\$')
    def matches(msg_topic):
        if re.match('^'+topic_re+'$', msg_topic):
            return True
        return False

    def inner(func):
        global notify_modules
        notify_modules.append({
            "name": f"{func.__module__}.{func.__name__}",
            "topic": topic,
            "matches": matches,
            "callback": func,
        })
        return func
    return inner
