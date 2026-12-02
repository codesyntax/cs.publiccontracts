# -*- coding: utf-8 -*-
from Acquisition import aq_parent
from plone.app.dexterity import textindexer
from collective.z3cform.datagridfield.datagridfield import DataGridFieldFactory
from collective.z3cform.datagridfield.row import DictRow
from cs.publiccontracts import _
from plone.app.event.base import date_speller
from plone.app.multilingual.dx.interfaces import ILanguageIndependentField
from plone.app.textfield import RichText
from plone.autoform.directives import widget
from plone.dexterity.content import Container
from zope import schema
from zope.component import getUtility
from zope.interface import alsoProvides
from zope.interface import implementer
from zope.interface import Interface
from zope.schema.interfaces import IVocabularyFactory
from plone import api


class IDatesRowSchema(Interface):
    title = schema.TextLine(
        title=_("Date title"),
        description=_("Date title description"),
        required=False,
    )
    day = schema.Datetime(
        title=_("Day"),
        required=False,
    )


class IContract(Interface):
    """
    Public Contract
    """

    textindexer.searchable("file_number")
    file_number = schema.TextLine(
        title=_("File Number"),
        description=_("Contract file number"),
        required=True,
    )

    file_type = schema.Choice(
        title=_("File Type"),
        description=_("Contract Type"),
        vocabulary="cs.publiccontracts.ContractTypesVocabulary",
        required=False,
    )

    file_procedure = schema.Choice(
        title=_("File Procedure"),
        description=_("Contract Procedure"),
        vocabulary="cs.publiccontracts.ContractProceduresVocabulary",
        required=False,
    )

    file_processing = schema.Choice(
        title=_("File Processing"),
        description=_("Contract Processing"),
        vocabulary="cs.publiccontracts.ContractProcessingsVocabulary",
        required=False,
    )

    file_organization = schema.Choice(
        title=_("File organization"),
        description=_("Contract organization"),
        vocabulary="cs.publiccontracts.ContractOrganizationsVocabulary",
        required=False,
    )

    file_body = schema.Choice(
        title=_("File body"),
        description=_("Contract body"),
        vocabulary="cs.publiccontracts.ContractBodiesVocabulary",
        required=False,
    )

    file_state = schema.Choice(
        title=_("File State"),
        description=_("Contract State"),
        vocabulary="cs.publiccontracts.ContractStatesVocabulary",
        required=False,
    )

    last_date = schema.Datetime(
        title=_("Last Date"),
        description=_("Last date for the submission of tenders"),
        required=False,
    )

    textindexer.searchable("file_number")
    info = RichText(
        title=_("info"),
        description=_("Contract information"),
        required=False,
    )

    widget(dates=DataGridFieldFactory)
    dates = schema.List(
        title="Dates",
        required=False,
        value_type=DictRow(title="Dates", schema=IDatesRowSchema),
        default=[],
    )


alsoProvides(IContract["file_number"], ILanguageIndependentField)
alsoProvides(IContract["file_type"], ILanguageIndependentField)
alsoProvides(IContract["file_procedure"], ILanguageIndependentField)
alsoProvides(IContract["file_processing"], ILanguageIndependentField)
# alsoProvides(IContract["file_state"], ILanguageIndependentField)
alsoProvides(IContract["last_date"], ILanguageIndependentField)


def get_vocabulary(name, context):
    factory = getUtility(IVocabularyFactory, name)
    return factory(context)


@implementer(IContract)
class Contract(Container):
    def file_type_string(self):
        vocabulary = get_vocabulary("cs.publiccontracts.ContractTypesVocabulary", self)
        try:
            term = vocabulary.getTerm(self.file_type)
            return term and term.title or None
        except LookupError:
            return None

    def file_procedure_string(self):
        vocabulary = get_vocabulary(
            "cs.publiccontracts.ContractProceduresVocabulary", self
        )
        try:
            term = vocabulary.getTerm(self.file_procedure)
            return term and term.title or None
        except LookupError:
            return None

    def file_processing_string(self):
        vocabulary = get_vocabulary(
            "cs.publiccontracts.ContractProcessingsVocabulary", self
        )
        try:
            term = vocabulary.getTerm(self.file_processing)
            return term and term.title or None
        except LookupError:
            return None

    def file_body_string(self):
        vocabulary = get_vocabulary("cs.publiccontracts.ContractBodiesVocabulary", self)
        try:
            term = vocabulary.getTerm(self.file_body)
            return term and term.title or None
        except LookupError:
            return None

    def file_organization_string(self):
        vocabulary = get_vocabulary(
            "cs.publiccontracts.ContractOrganizationsVocabulary", self
        )
        try:
            term = vocabulary.getTerm(self.file_organization)
            return term and term.title or None
        except LookupError:
            return None

    def file_state_string(self):
        vocabulary = get_vocabulary("cs.publiccontracts.ContractStatesVocabulary", self)
        try:
            term = vocabulary.getTerm(self.file_state)
            return term and term.title or None
        except LookupError:
            return None

    def files(self):
        files_list = api.content.find(
            context=self, portal_type="File", sort_on="getObjPositionInParent"
        )
        return [file.getObject() for file in files_list]

    def contract_state_index(self):
        return self.file_state

    def has_hour(self, date):
        return date_speller(self, date)["hour"] or date_speller(self, date)["minute"]
