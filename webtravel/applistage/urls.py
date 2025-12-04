"""
URL configuration for webtravel project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from applistage import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # applistage
    path('home/', views.home, name='home'),
    path('dashboard/', views.tableau_de_bord_admin, name='admin_dashboard'),
    path('offres/create', views.creerOffre, name='creerOffre'),
    path('offres/', views.offres, name='offres'),
    path('offres/<int:IDOffre>', views.offre, name='offre_detail'),
    path('offres/<int:IDOffre>/candidater/', views.candidater, name='candidater_offre'),
    path('offres/<int:IDOffre>/etat/', views.changer_etat_offre, name='changer_etat_offre'),
    path('offres/<int:IDOffre>/etat/responsable/', views.changer_etat_offre_responsable, name='changer_etat_offre_responsable'),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
