from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response

# Create your views here.


class CpuAPIView(APIView):
    def get(self, request) -> Response:
        return Response(
            {
                "CPU": {
                    "model": "AMD EPYC 7R13 Processor",
                    "utilisation": 0.04030226700251893,
                    "temperatures": [],
                    "frequencies": {
                        "cpu0": {"now": None, "min": None, "base": None, "max": None},
                        "cpu1": {"now": None, "min": None, "base": None, "max": None},
                        "cpu2": {"now": None, "min": None, "base": None, "max": None},
                        "cpu3": {"now": None, "min": None, "base": None, "max": None},
                        "cpu4": {"now": None, "min": None, "base": None, "max": None},
                        "cpu5": {"now": None, "min": None, "base": None, "max": None},
                        "cpu6": {"now": None, "min": None, "base": None, "max": None},
                        "cpu7": {"now": None, "min": None, "base": None, "max": None},
                    },
                    "count": 8,
                    "cache": 512,
                    "cores": 4,
                }
            }
        )


class MemoryAPIView(APIView):
    def get(self, request) -> Response:
        return Response(
            {
                "Memory": {
                    "total": 32911475,
                    "available": 23550530,
                    "cached": 13869601,
                    "swap_total": 0,
                    "swap_available": 0,
                    "processes": 2,
                }
            }
        )


class StorageAPIView(APIView):
    def get(self, request) -> Response:
        return Response(
            {
                "Storages": {
                    "Tmp": {
                        "icon": "folder",
                        "total": 430987356569.6,
                        "available": 67441446912,
                    }
                }
            }
        )


class NetworkAPIView(APIView):
    def get(self, request) -> Response:
        return Response(
            {
                "network": {
                    "interface": "eth0",
                    "speed": 10000,
                    "rx": 77071,
                    "tx": 3427387,
                }
            }
        )


class HostAPIView(APIView):
    def get(self, request) -> Response:
        return Response(
            {
                "host": {
                    "uptime": 45462.53,
                    "os": "Debian GNU/Linux 12 (bookworm)",
                    "hostname": "srv-ceukaoarrk0bnkuggf1g-hibernate-656c85587-84s42",
                    "app_memory": "30696",
                    "loadavg": [1.4, 2.34, 2.55],
                }
            }
        )
