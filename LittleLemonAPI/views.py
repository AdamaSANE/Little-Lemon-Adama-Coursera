import json
from datetime import datetime

from django.core import serializers
from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import Group, User
from rest_framework import generics, status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking, Cart, Category, MenuItem, Order, OrderItem
from .permissions import IsDeliveryCrewUser, IsManagerUser
from .serializers import CartSerializer, CategorySerializer, MenuItemSerializer, OrderSerializer, UserSerializer


def bookings_page(request):
    return render(request, "bookings.html")


@csrf_exempt
def bookings(request):
    if request.method == "POST":
        data = json.load(request)
        exists = Booking.objects.filter(reservation_date=data["reservation_date"]).filter(
            reservation_slot=data["reservation_slot"]
        ).exists()
        if not exists:
            booking = Booking(
                first_name=data["first_name"],
                reservation_date=data["reservation_date"],
                reservation_slot=data["reservation_slot"],
            )
            booking.save()
        else:
            return HttpResponse('{"error":1}', content_type="application/json")

    date = request.GET.get("date", datetime.today().date())
    date_bookings = Booking.objects.all().filter(reservation_date=date)
    booking_json = serializers.serialize("json", date_bookings)
    return HttpResponse(booking_json, content_type="application/json")


class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsAdminUser()]


class MenuItemListCreateView(generics.ListCreateAPIView):
    queryset = MenuItem.objects.select_related("category").all()
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsAdminUser()]

    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category__id=category)
        ordering = self.request.query_params.get("ordering")
        if ordering in ["price", "-price"]:
            queryset = queryset.order_by(ordering)
        return queryset

    def perform_create(self, serializer):
        category_id = serializer.validated_data.pop("category_id")
        serializer.save(category=Category.objects.get(id=category_id))


class MenuItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.select_related("category").all()
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsAdminUser()]

    def perform_update(self, serializer):
        category_id = serializer.validated_data.pop("category_id", None)
        if category_id is not None:
            serializer.save(category=Category.objects.get(id=category_id))
        else:
            serializer.save()


class ManagerListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        users = User.objects.filter(groups__name="Manager").distinct()
        return Response(UserSerializer(users, many=True).data)

    def post(self, request):
        user_id = request.data.get("userId")
        user = User.objects.get(id=user_id)
        group, _ = Group.objects.get_or_create(name="Manager")
        user.groups.add(group)
        return Response({"message": "user added to the manager group"}, status=status.HTTP_201_CREATED)


class ManagerDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def delete(self, request, pk):
        user = User.objects.get(pk=pk)
        group = Group.objects.get(name="Manager")
        user.groups.remove(group)
        return Response(status=status.HTTP_204_NO_CONTENT)


class DeliveryCrewListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsManagerUser]

    def get(self, request):
        users = User.objects.filter(groups__name="Delivery crew").distinct()
        return Response(UserSerializer(users, many=True).data)

    def post(self, request):
        user_id = request.data.get("userId")
        user = User.objects.get(id=user_id)
        group, _ = Group.objects.get_or_create(name="Delivery crew")
        user.groups.add(group)
        return Response({"message": "user added to the delivery crew group"}, status=status.HTTP_201_CREATED)


class DeliveryCrewDetailView(APIView):
    permission_classes = [IsAuthenticated, IsManagerUser]

    def delete(self, request, pk):
        user = User.objects.get(pk=pk)
        group = Group.objects.get(name="Delivery crew")
        user.groups.remove(group)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CartListCreateView(generics.ListCreateAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user).select_related("menuitem")

    def perform_create(self, serializer):
        menuitem = serializer.validated_data["menuitem"]
        quantity = serializer.validated_data.get("quantity", 1)
        cart_item, created = Cart.objects.get_or_create(
            user=self.request.user,
            menuitem=menuitem,
            defaults={"quantity": quantity},
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        serializer.instance = cart_item


class CartDetailView(generics.DestroyAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)


class OrderListCreateView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff or self.request.user.groups.filter(name__in=["Manager", "Delivery crew"]).exists():
            return Order.objects.all().prefetch_related("order_items__menuitem")
        return Order.objects.filter(user=self.request.user).prefetch_related("order_items__menuitem")

    def perform_create(self, serializer):
        cart_items = Cart.objects.filter(user=self.request.user).select_related("menuitem")
        order = Order.objects.create(user=self.request.user, total=0)
        total = 0
        for item in cart_items:
            order_item = OrderItem.objects.create(
                order=order,
                menuitem=item.menuitem,
                quantity=item.quantity,
            )
            total += float(order_item.price)
        order.total = total
        order.save(update_fields=["total"])
        cart_items.delete()
        serializer.instance = order


class OrderDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.all().prefetch_related("order_items__menuitem")

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsManagerUser()]


class DeliveryCrewOrderListView(APIView):
    permission_classes = [IsAuthenticated, IsDeliveryCrewUser]

    def get(self, request):
        orders = Order.objects.filter(delivery_crew=request.user).prefetch_related("order_items__menuitem")
        return Response(OrderSerializer(orders, many=True).data)

    def patch(self, request, pk):
        order = Order.objects.get(pk=pk, delivery_crew=request.user)
        order.status = request.data.get("status", order.status)
        order.save(update_fields=["status"])
        return Response(OrderSerializer(order).data)


class ManagerOrderAssignView(APIView):
    permission_classes = [IsAuthenticated, IsManagerUser]

    def patch(self, request, pk):
        order = Order.objects.get(pk=pk)
        delivery_crew_id = request.data.get("delivery_crew_id") or request.data.get("delivery_crew")
        if delivery_crew_id is not None:
            order.delivery_crew = User.objects.get(pk=delivery_crew_id)
        if "status" in request.data:
            order.status = request.data.get("status")
        order.save()
        return Response(OrderSerializer(order).data)
