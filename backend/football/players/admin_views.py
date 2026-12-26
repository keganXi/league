from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import redirect, render

from players.forms_admin import QuickAddPlayerForm


@staff_member_required
def quick_add_player(request):
    if request.method == "POST":
        form = QuickAddPlayerForm(request.POST, request.FILES)
        if form.is_valid():
            player = form.save()
            messages.success(
                request,
                "{} has been added to {}.".format(player.full_name, player.club.name),
            )
            return redirect("quick_add_player")
    else:
        form = QuickAddPlayerForm()

    return render(request, "admin/players/quick_add_player.html", {"form": form})
