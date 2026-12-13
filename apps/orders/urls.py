from django.urls import path

from apps.orders import views

app_name = "orders"

urlpatterns = [
    path("uzsakymai/", views.order_list, name="order_list"),
    path("uzsakymai/naujas/", views.order_create, name="order_create"),
    path("uzsakymai/<int:pk>/", views.order_detail, name="order_detail"),
    path("uzsakymai/<int:pk>/redaguoti/", views.order_edit, name="order_edit"),
    path(
        "uzsakymai/<int:pk>/priskirti-meistra/",
        views.assign_master,
        name="assign_master",
    ),
    path(
        "uzsakymai/<int:pk>/prideti-dalis/", views.order_add_part, name="order_add_part"
    ),
    path("dalys/paieska/", views.part_search, name="part_search"),
]
