import requests
import logging

log = logging.getLogger('suse_notify')

ntfy_topic_prexix = ''

def set_ntfy_topic_prefix(topic_prefix):
    global ntfy_topic_prexix
    ntfy_topic_prexix = topic_prefix

# See https://docs.ntfy.sh/publish/#publish-as-json for possible arguments

def ntfy_sh(topic, msg, **kwargs):
    kwargs['topic'] = ntfy_topic_prexix + topic
    kwargs['message'] = msg
    if kwargs.get('icon') == 'openqa':
        kwargs['icon'] = 'https://raw.githubusercontent.com/os-autoinst/openQA/refs/heads/master/assets/images/logo-16.png'
    log.debug(f"Sending ntfy.sh message: {kwargs}")
    requests.post("https://ntfy.sh/", json=kwargs)

def instance_baseurl(topic):
    if topic.startswith('opensuse.openqa'):
        return 'https://openqa.opensuse.org'
    if topic.startswith('suse.openqa'):
        return 'https://openqa.suse.de'

