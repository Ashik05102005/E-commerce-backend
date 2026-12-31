from rest_framework.routers import DefaultRouter
from .views import WishlistItemViewSetAPI

router = DefaultRouter()
router.register('',WishlistItemViewSetAPI , basename='wishlist')
urlpatterns = router.urls