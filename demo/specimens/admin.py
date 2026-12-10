from django.contrib import admin

from demo.specimens.models import Keyword, Person, Sample

admin.site.register(Keyword)
admin.site.register(Person)
admin.site.register(Sample, filter_horizontal=("keywords", "contributors"))
