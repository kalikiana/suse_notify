#!/usr/bin/python3

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + '/..'))

import json
import argparse
import logging
import logging.handlers

import pika

from suse_notify import notifications
from suse_notify import set_ntfy_topic_prefix

parser = argparse.ArgumentParser(description='SUSE Notify')
parser.add_argument('--syslog', action='store_true', help='Log to syslog')
parser.add_argument('-v', '--verbose', action='store_true', help='Set log to DEBUG')
parser.add_argument('--production', action='store_true', help="Don't prefix all ntfy.sh topics with 'test-'. Don't use unless you know what you are doing to avoid double messages and spamming users with test messages")
args = parser.parse_args()


# initialize logging
log = logging.getLogger('suse_notify')
loglevel = logging.DEBUG if args.verbose else logging.INFO
log.setLevel(loglevel)
log.propagate = False
if args.syslog:
    loghandler = logging.handlers.SysLogHandler(address = '/dev/log')
    formatter = logging.Formatter('suse_notify: %(message)s')
    loghandler.setFormatter(formatter)
else:
    loghandler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter('[%(asctime)s] %(levelname)+8s: %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    loghandler.setFormatter(formatter)
log.addHandler(loghandler)

if not args.production:
    log.warning("Running in testing mode! To prevent spamming users, all ntfy.sh topics will be prefixed with 'test-'.")
    set_ntfy_topic_prefix('test-')

notifications.init()


connection = pika.BlockingConnection(pika.URLParameters("amqps://opensuse:opensuse@rabbit.opensuse.org?heartbeat=5"))
channel = connection.channel()
channel.exchange_declare(exchange='pubsub', exchange_type='topic', passive=True, durable=True)
result = channel.queue_declare(queue='', exclusive=True)
queue_name = result.method.queue
for notify_module in notifications.notify_modules:
    log.info(f"Subscribing topic {notify_module['topic']}")
    channel.queue_bind(exchange='pubsub',
                       queue=queue_name,
                       routing_key=notify_module['topic'])


def callback(ch, method, properties, body):
    j = None
    for notify_module in notifications.notify_modules:
        if notify_module['matches'](method.routing_key):
            if not j:
                try:
                    j = json.loads(body)
                except json.decoder.JSONDecodeError:
                    j = body
                log.debug(f'Handling msg for {method.routing_key}')
                log.debug(body)
            log.debug(f"Calling {notify_module['name']}")
            notify_module['callback'](method.routing_key, j)

channel.basic_consume(on_message_callback=callback,
                      queue=queue_name,
                      auto_ack=True)

log.info("Waiting for messages")
channel.start_consuming()
