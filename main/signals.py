
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.core.mail import send_mail

from .models import Task


@receiver(pre_save, sender=Task)
def remember_old_task_values(sender, instance, **kwargs):
    if instance.pk:
        try:
            old_task = Task.objects.get(pk=instance.pk)
            instance._old_status = old_task.status
            instance._old_is_closed = old_task.is_closed
        except Task.DoesNotExist:
            instance._old_status = None
            instance._old_is_closed = None
    else:
        instance._old_status = None
        instance._old_is_closed = None


@receiver(post_save, sender=Task)
def send_task_notification(sender, instance, created, **kwargs):
    if created:
        return

    if not instance.owner or not instance.owner.email:
        return

    old_status = instance._old_status
    old_is_closed = instance._old_is_closed

    status_changed = old_status != instance.status
    task_closed = not old_is_closed and instance.is_closed

    if not status_changed and not task_closed:
        return

    subject = 'Уведомление об изменении задачи'

    message = f'Здравствуйте, {instance.owner.username}!\n\n'
    message += f'Ваша задача "{instance.title}" была изменена.\n'

    if status_changed:
        message += (
            f'Новый статус: {instance.get_status_display()}.\n'
        )

    if task_closed:
        message += 'Задача была закрыта.\n'

    send_mail(
        subject,
        message,
        None,
        [instance.owner.email],
        fail_silently=False
    )
