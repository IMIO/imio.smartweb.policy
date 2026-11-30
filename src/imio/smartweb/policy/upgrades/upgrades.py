# -*- coding: utf-8 -*-

from imio.smartweb.policy.utils import add_iam_folder
from imio.smartweb.policy.utils import get_ts_api_base_url
from plone import api
from plone.app.workflow.remap import remap_workflow
from plone.registry.interfaces import IRegistry
from Products.CMFPlone.utils import get_installer
from zope.component import getUtility
import logging

logger = logging.getLogger("imio.smartweb.policy")
PROFILEID = "profile-imio.smartweb.policy:default"


def configure_first_official_release(context):
    portal_setup = api.portal.get_tool("portal_setup")
    portal_setup.runAllImportStepsFromProfile("profile-pas.plugins.imio:default")
    portal_setup.runImportStepFromProfile(PROFILEID, "typeinfo")
    portal_setup.runImportStepFromProfile(PROFILEID, "viewlets")


def reload_types(context):
    portal_setup = api.portal.get_tool("portal_setup")
    portal_setup.runImportStepFromProfile(PROFILEID, "typeinfo")


def transform_old_iam_link_to_iam_folder(context):
    portal = api.portal.get()
    obj = portal.get("i-am") or portal.get("je-suis")
    if obj is not None:
        if obj.portal_type != "Link":
            return
        else:
            api.content.delete(obj=obj)
    current_lang = api.portal.get_current_language()[:2]
    add_iam_folder(portal, current_lang)


def restore_links_workflow(context):
    portal = api.portal.get()
    remap_workflow(portal, type_ids=("Link",), chain="(Default)")


def reload_viewlets(context):
    portal_setup = api.portal.get_tool("portal_setup")
    portal_setup.runImportStepFromProfile(PROFILEID, "viewlets")


def uninstall_z3cform_select2(context):
    installer = get_installer(context)
    installer.uninstall_product("collective.z3cform.select2")


def install_kimug(context):
    portal_setup = api.portal.get_tool("portal_setup")
    portal_setup.runAllImportStepsFromProfile("profile-pas.plugins.kimug:default")


def set_keycloak_login_group(context):
    acl_users = api.portal.get_tool("acl_users")
    oidc = acl_users.get("oidc")
    if oidc is not None:
        oidc.allowed_groups = ["iA.Smartweb"]
    else:
        logger.warning("OIDC plugin not found in acl_users; cannot set allowed_groups.")


def uninstall_plone_patternslib(context):
    product = "plone.patternslib"
    installer = get_installer(context)
    if not installer.is_product_installable(product):
        # plone.patternslib is not present on all instance ?!
        return
    if installer.is_product_installed(product):
        installer.uninstall_product("plone.patternslib")


def clean_ts_api_url(context):
    url_before = api.portal.get_registry_record("smartweb.url_ts")
    if not url_before:
        logger.info("TS api URL is empty in registry, nothing to clean.")
        return
    url_after = get_ts_api_base_url()
    if url_before == url_after:
        logger.info(
            f"TS api URL {url_before} is already clean in registry, nothing to do."
        )
        return
    if url_after is None:
        logger.warning(
            f"TS api URL {url_before} is not valid, cannot be cleaned. Please check the value in the registry."
        )
        return
    api.portal.set_registry_record("smartweb.url_ts", url_after)
    logger.info(f"TS api URL {url_before} cleaned in registry. New value: {url_after}.")


def install_omnia_tinymce(context):
    portal_setup = api.portal.get_tool("portal_setup")
    portal_setup.runAllImportStepsFromProfile("profile-imio.omnia.tinymce:default")


def install_omnia_assistant(context):
    # Not a profile re-import: sites that installed it by hand keep their settings.
    installer = get_installer(context)
    if not installer.is_product_installed("imio.omnia.assistant"):
        installer.install_product("imio.omnia.assistant")


OMNIA_MCP_SERVERS_RECORD = (
    "imio.omnia.assistant.browser.controlpanel.IOmniaAssistantSettings.mcp_servers"
)


def check_omnia_mcp_server(context):
    registry = getUtility(IRegistry)
    if OMNIA_MCP_SERVERS_RECORD not in registry.records:
        # Assistant uninstalled on this site: nothing to check.
        return
    servers = registry[OMNIA_MCP_SERVERS_RECORD] or []
    if "omnia" not in servers:
        registry[OMNIA_MCP_SERVERS_RECORD] = [*servers, "omnia"]


def forget_imio_prometheus(context):
    portal_setup = api.portal.get_tool("portal_setup")
    portal_setup.unsetLastVersionForProfile("imio.prometheus:default")
