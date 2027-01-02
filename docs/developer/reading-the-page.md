# Reading the page

A part fills itself from the values the page already carries (the title, the
filterset, the page of rows), and each value can be given on the part's own tag
instead. A part never fails because a value is missing. It draws nothing, or
less, so a part works on a page that has no django-mvp page context at all.
With Cotton's context isolation on, a part reads nothing from the page, and the
values to pass are the ones on its tag. The toolbar then draws no filter panel
of its own, because it has no filterset to read.
