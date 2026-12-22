from .views import country_crud, os_crud, vendor_crud

app_name = 'commons'

urlpatterns = [
    *vendor_crud.get_urls('vendors'),
    *country_crud.get_urls('countries'),
    *os_crud.get_urls('operating-systems'),
]
