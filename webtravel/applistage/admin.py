from django.contrib import admin

# Register your models here.
from applistage.models import Offre, Application
admin.site.register(Offre)
admin.site.register(Application)