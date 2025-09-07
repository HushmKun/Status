from django.urls import path
from .views import CpuAPIView, MemoryAPIView, StorageAPIView, NetworkAPIView, HostAPIView

urlpatterns = [
    path("cpu/", CpuAPIView.as_view()),
    path("ram/", MemoryAPIView.as_view()),
    path("storage/", StorageAPIView.as_view()),
    path("network/", NetworkAPIView.as_view()),
    path("host/", HostAPIView.as_view()),
]
