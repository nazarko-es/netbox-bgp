from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import pre_delete
from django.utils.translation import gettext as _

from dcim.models import Location, Rack, RackGroup, Region, Site, SiteGroup
from utilities.exceptions import AbortRequest
from virtualization.models import Cluster, ClusterGroup

from .models import ASPathList, BGPPeerGroup, CommunityList, PrefixList, Redistributing, RoutingPolicy


def protect_bgp_scope(sender, instance, using, **kwargs):
    scope_type = ContentType.objects.db_manager(using).get_for_model(sender)
    references = [
        model.objects.using(using).filter(scope_type=scope_type, scope_id=instance.pk).order_by().values('pk')
        for model in (ASPathList, BGPPeerGroup, CommunityList, PrefixList, Redistributing, RoutingPolicy)
    ]
    # Check all references without exposing names or IDs of objects the user cannot view.
    if references[0].union(*references[1:], all=True).exists():
        raise AbortRequest(_("This object is used as a BGP scope. Change or clear its BGP assignments before deleting it."))


for model in (Region, SiteGroup, Site, Location, RackGroup, Rack, ClusterGroup, Cluster):
    pre_delete.connect(protect_bgp_scope, sender=model)
