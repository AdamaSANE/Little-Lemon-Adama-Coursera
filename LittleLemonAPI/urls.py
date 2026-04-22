from django.urls import path

from .views import (
    bookings,
    bookings_page,
    CartDetailView,
    CartListCreateView,
    CategoryListCreateView,
    DeliveryCrewDetailView,
    DeliveryCrewListCreateView,
    DeliveryCrewOrderListView,
    ManagerDetailView,
    ManagerListCreateView,
    ManagerOrderAssignView,
    MenuItemDetailView,
    MenuItemListCreateView,
    OrderDetailView,
    OrderListCreateView,
)

urlpatterns = [
    path("bookings", bookings),
    path("bookings-page", bookings_page),
    path("categories", CategoryListCreateView.as_view()),
    path("menu-items", MenuItemListCreateView.as_view()),
    path("menu-items/<int:pk>", MenuItemDetailView.as_view()),
    path("groups/manager/users", ManagerListCreateView.as_view()),
    path("groups/manager/users/<int:pk>", ManagerDetailView.as_view()),
    path("groups/delivery-crew/users", DeliveryCrewListCreateView.as_view()),
    path("groups/delivery-crew/users/<int:pk>", DeliveryCrewDetailView.as_view()),
    path("cart/menu-items", CartListCreateView.as_view()),
    path("cart/menu-items/<int:pk>", CartDetailView.as_view()),
    path("orders", OrderListCreateView.as_view()),
    path("orders/<int:pk>", OrderDetailView.as_view()),
    path("delivery-crew/orders", DeliveryCrewOrderListView.as_view()),
    path("delivery-crew/orders/<int:pk>", DeliveryCrewOrderListView.as_view()),
    path("manager/orders/<int:pk>", ManagerOrderAssignView.as_view()),
]
