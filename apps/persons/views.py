"""Person API views."""

from rest_framework import generics

from apps.persons.models import Person
from apps.persons.serializers import PersonSerializer


class PersonListCreateView(generics.ListCreateAPIView):
    """List existing persons or create a new person."""

    queryset = Person.objects.all()
    serializer_class = PersonSerializer


class PersonDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a person by UUID."""

    queryset = Person.objects.all()
    serializer_class = PersonSerializer
