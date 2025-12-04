from django.db import models
from django.contrib.auth.models import User

class Ville(models.Model):
    IDVille = models.AutoField(primary_key=True)
    NomVille = models.CharField(max_length=100)
    NomPays = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.NomVille} ({self.NomPays})"

class Voyage(models.Model):
    IDVoyage = models.AutoField(primary_key=True)
    NomVoyage = models.CharField(max_length=100)
    Prix = models.DecimalField(max_digits=10, decimal_places=2)
    image=models.ImageField(default = 'imagesVoyages/default.png', upload_to='imagesVoyages')

    def __str__(self):
        return f"{self.NomVoyage} - {self.Prix}€"

class Etape(models.Model):
    IDEtape = models.AutoField(primary_key=True)
    voyage = models.ForeignKey(Voyage, on_delete=models.CASCADE)
    ville = models.ForeignKey(Ville, on_delete=models.CASCADE)
    Nb_Jours = models.CharField(max_length=100)

    class Meta:
        unique_together = ('voyage', 'ville')

    def __str__(self) -> str :
        vil = self.ville
        voy = self.voyage
        return f"{vil.NomVille} +  est une étape de  + {voy.NomVoyage} + ( +{self.Nb_Jours} + jours)"
    

class Offre(models.Model):
    class State(models.TextChoices):
        ATTENTE = 'ATTENTE', 'En attente de validation'
        VALIDEE = 'VALIDEE', 'Validée'
        REFUSEE = 'REFUSEE', 'Refusée'
        CLOTUREE = 'CLOTUREE', 'Clôturée'
    IDOffre = models.AutoField(primary_key=True)
    Organisme = models.CharField(max_length=100)
    NomContact = models.CharField(max_length=100)
    PrenomContact = models.CharField(max_length=100)
    MailContact = models.EmailField()
    DateHeureCreation = models.DateTimeField(auto_now_add=True)
    Titre = models.CharField(max_length=100)
    Description = models.TextField()
    Etat = models.CharField(max_length=10, choices=State.choices, default=State.ATTENTE)

    def __str__(self):
        return f"{self.Titre} ({self.Organisme})"
    
    @property
    def applications_count(self):
        return self.applications.count()
    
class Application(models.Model):
    Offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name="applications")
    Etudiant = models.ForeignKey(User, on_delete=models.CASCADE)
    DateHeure = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('Offre', 'Etudiant')

    def __str__(self):
        return f"{self.Etudiant.username} -> {self.Offre.Titre}"
    