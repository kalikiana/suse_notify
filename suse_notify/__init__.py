import requests

# See https://docs.ntfy.sh/publish/#publish-as-json for possible arguments

def ntfy_sh(topic, msg, **kwargs):
    kwargs['topic'] = topic
    kwargs['message'] = msg
    if kwargs.get('icon') == 'openqa':
        kwargs['icon'] = 'https://raw.githubusercontent.com/os-autoinst/openQA/refs/heads/master/assets/images/logo-16.png'
    requests.post("https://ntfy.sh/", json=kwargs)

def instance_baseurl(topic):
    if topic.startswith('opensuse.openqa'):
        return 'https://openqa.opensuse.org'
    if topic.startswith('suse.openqa'):
        return 'https://openqa.suse.de'

