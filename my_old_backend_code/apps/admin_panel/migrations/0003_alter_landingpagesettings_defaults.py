from django.db import migrations, models

def set_default_values(apps, schema_editor):
    LandingPageSettings = apps.get_model('admin_panel', 'LandingPageSettings')
    # Mettre à jour les instances existantes
    for settings in LandingPageSettings.objects.all():
        if not settings.faq_en:
            settings.faq_en = []
        if not settings.faq_ar:
            settings.faq_ar = []
        if not settings.terms_conditions_en:
            settings.terms_conditions_en = ""
        if not settings.terms_conditions_ar:
            settings.terms_conditions_ar = ""
        if not settings.privacy_policy_en:
            settings.privacy_policy_en = ""
        if not settings.privacy_policy_ar:
            settings.privacy_policy_ar = ""
        if not settings.whatsapp_number:
            settings.whatsapp_number = ""
        settings.save()

class Migration(migrations.Migration):

    dependencies = [
        ('admin_panel', '0002_alter_adminsettings_updated_by_landingpagesettings'),
    ]

    operations = [
        migrations.AlterField(
            model_name='landingpagesettings',
            name='terms_conditions_en',
            field=models.TextField(default='', verbose_name='Terms and Conditions (English)'),
        ),
        migrations.AlterField(
            model_name='landingpagesettings',
            name='privacy_policy_en',
            field=models.TextField(default='', verbose_name='Privacy Policy (English)'),
        ),
        migrations.AlterField(
            model_name='landingpagesettings',
            name='faq_en',
            field=models.JSONField(default=list, help_text='List of questions and answers in JSON format', verbose_name='FAQ (English)'),
        ),
        migrations.AlterField(
            model_name='landingpagesettings',
            name='terms_conditions_ar',
            field=models.TextField(default='', verbose_name='Terms and Conditions (Arabic)'),
        ),
        migrations.AlterField(
            model_name='landingpagesettings',
            name='privacy_policy_ar',
            field=models.TextField(default='', verbose_name='Privacy Policy (Arabic)'),
        ),
        migrations.AlterField(
            model_name='landingpagesettings',
            name='faq_ar',
            field=models.JSONField(default=list, help_text='List of questions and answers in JSON format', verbose_name='FAQ (Arabic)'),
        ),
        migrations.AlterField(
            model_name='landingpagesettings',
            name='whatsapp_number',
            field=models.CharField(default='', max_length=20, verbose_name='WhatsApp Number'),
        ),
        migrations.RunPython(set_default_values),
    ]