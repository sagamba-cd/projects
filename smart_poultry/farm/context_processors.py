from .models import Message

def reply_notifications(request):
    if request.user.is_authenticated:
        # Farmer: count advisor replies
        if request.user.role == 'farmer':
            reply_count = Message.objects.filter(sender=request.user, reply__isnull=False).count()
        # Advisor: count pending farmer reports
        elif request.user.role == 'advisor':
            reply_count = Message.objects.filter(receiver=request.user, reply__isnull=True).count()
        else:
            reply_count = 0
    else:
        reply_count = 0

    return {'reply_count': reply_count}
