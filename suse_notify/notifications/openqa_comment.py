from suse_notify.notifications import amqp_subscribe
from suse_notify import ntfy_sh, instance_baseurl

@amqp_subscribe('opensuse.openqa.comment.create')
def openqa_comment(topic, payload):
    if not payload['job_id']:
        return
    job_link = f"{instance_baseurl(topic)}/t{payload['job_id']}"
    ntfy_sh("o3-comments", f"{payload['text']}\n\n{job_link}", icon='openqa')
