import base64
import json
import tempfile
from pathlib import Path

from django.test import SimpleTestCase, override_settings

from coremis_app_integration.esb_client.envelope import (
    _compact_json, raw_json_member, signed_content_candidates,
)
from coremis_app_integration.govesb_inbound import signed_reply, verify_inbound


class RawJsonMemberTest(SimpleTestCase):
    def test_returns_exact_source_text(self):
        raw = '{ "data" : {"a": 1.0, "u": "\\/x\\u00e9"} , "signature":"S"}'
        self.assertEqual(raw_json_member(raw, 'data'), '{"a": 1.0, "u": "\\/x\\u00e9"}')
        self.assertEqual(raw_json_member(raw, 'signature'), '"S"')
        self.assertEqual(raw_json_member(raw.encode(), 'data'), '{"a": 1.0, "u": "\\/x\\u00e9"}')

    def test_order_and_nesting_do_not_matter(self):
        raw = '{"signature":"S","x":{"data":"inner"},"data":[1,{"data":2}]}'
        self.assertEqual(raw_json_member(raw, 'data'), '[1,{"data":2}]')

    def test_missing_or_broken(self):
        self.assertIsNone(raw_json_member('{"signature":"S"}', 'data'))
        self.assertIsNone(raw_json_member('[1,2]', 'data'))
        self.assertIsNone(raw_json_member('{"data":', 'data'))
        self.assertIsNone(raw_json_member(None, 'data'))

    def test_candidates_put_raw_first_and_skip_duplicates(self):
        data = {'a': 1}
        self.assertEqual(signed_content_candidates('{"data": {"a": 1}}', data), ['{"a": 1}', '{"a":1}'])
        self.assertEqual(signed_content_candidates('{"data":{"a":1}}', data), ['{"a":1}'])
        self.assertEqual(signed_content_candidates(None, data), ['{"a":1}'])


def _keys():
    from ellipticcurve import PrivateKey
    ours, esb = PrivateKey(), PrivateKey()
    folder = Path(tempfile.mkdtemp())
    (folder / 'client.pem').write_text(ours.toPem())
    esb_pub = base64.b64encode(esb.publicKey().toDer()).decode()
    return ours, esb, folder / 'client.pem', esb_pub


class SignatureOverRawTextTest(SimpleTestCase):
    def setUp(self):
        self.ours, self.esb, self.key_path, self.esb_pub = _keys()

    def _esb(self):
        return {'ENABLED': True, 'CLIENT_PRIVATE_KEY': str(self.key_path),
                'GOV_ESB_PUBLIC_KEY_B64': self.esb_pub}

    def test_inbound_signed_over_non_compact_text_verifies_with_raw(self):
        from ellipticcurve import Ecdsa
        data_text = '{"esbBody": {"amount": 1.0, "path": "a\\/b"}}'
        raw = '{"data": ' + data_text + ', "signature": "' + Ecdsa.sign(data_text, self.esb).toBase64() + '"}'
        body = json.loads(raw)
        with override_settings(ESB=self._esb()):
            payload, verified, error = verify_inbound(body, raw)
            self.assertEqual((payload, verified, error), ({'amount': 1.0, 'path': 'a/b'}, True, None))
            # Re-serialising alone loses the original bytes, so it cannot verify this message.
            self.assertEqual(verify_inbound(body)[2], 'Invalid GovESB signature')

    def test_compact_fallback_still_verifies(self):
        from ellipticcurve import Ecdsa
        data = {'esbBody': {'a': 1}}
        body = {'data': data, 'signature': Ecdsa.sign(_compact_json(data), self.esb).toBase64()}
        with override_settings(ESB=self._esb()):
            self.assertEqual(verify_inbound(body)[:2], ({'a': 1}, True))

    def test_signed_reply_shape_and_signature(self):
        from ellipticcurve import Ecdsa
        from ellipticcurve import Signature as EcSignature
        with override_settings(ESB=self._esb()):
            text = signed_reply(True, esb_body={'message': {'x': 'é'}})
        reply = json.loads(text)
        self.assertEqual(reply['data'], {'success': True, 'esbBody': {'message': {'x': 'é'}}})
        self.assertTrue(Ecdsa.verify(raw_json_member(text, 'data'),
                                     EcSignature.fromBase64(reply['signature']), self.ours.publicKey()))

    def test_failure_reply_carries_message(self):
        with override_settings(ESB=self._esb()):
            reply = json.loads(signed_reply(False, message='Invalid GovESB signature'))
        self.assertEqual(reply['data'], {'success': False, 'message': 'Invalid GovESB signature'})
        self.assertIn('signature', reply)

    def test_unsigned_without_esb_or_usable_key(self):
        with override_settings(ESB=None):
            self.assertEqual(json.loads(signed_reply(True, esb_body={})), {'data': {'success': True, 'esbBody': {}}})
        with override_settings(ESB={**self._esb(), 'CLIENT_PRIVATE_KEY': '/nonexistent.pem'}):
            self.assertNotIn('signature', json.loads(signed_reply(False, message='x')))


class XmlEnvelopeTest(SimpleTestCase):
    def setUp(self):
        self.ours, self.esb, self.key_path, self.esb_pub = _keys()

    def _esb(self):
        return {'ENABLED': True, 'CLIENT_PRIVATE_KEY': str(self.key_path),
                'GOV_ESB_PUBLIC_KEY_B64': self.esb_pub}

    def test_request_is_signed_over_the_compact_data_element(self):
        from ellipticcurve import Ecdsa
        from ellipticcurve import Signature as EcSignature
        from coremis_app_integration.esb_client.envelope import EnvelopeBuilder, raw_xml_element
        from coremis_app_integration.esb_client.enums import ESBRequestType
        from coremis_app_integration.esb_client.signatures import SignatureService

        builder = EnvelopeBuilder(SignatureService(self.key_path, self.esb_pub))
        text = builder.build_xml(api_code='CODE1', payload={'requestdata': '<Gepg>\n  <A>1</A>\n  <B/>\n</Gepg>'},
                                 request_type=ESBRequestType.NORMAL)
        data = raw_xml_element(text, 'data')
        self.assertEqual(data, '<data><apiCode>CODE1</apiCode><esbBody><Gepg><A>1</A><B></B></Gepg></esbBody></data>')
        self.assertTrue(text.startswith('<esbrequest><data>') and text.endswith('</signature></esbrequest>'))
        signature = text.split('<signature>')[1].split('</signature>')[0]
        self.assertTrue(Ecdsa.verify(data, EcSignature.fromBase64(signature), self.ours.publicKey()))

    def _signed_by_esb(self, data):
        from ellipticcurve import Ecdsa
        return f'<esbrequest>{data}<signature>{Ecdsa.sign(data, self.esb).toBase64()}</signature></esbrequest>'

    def test_inbound_xml_verifies_over_the_received_text(self):
        from coremis_app_integration.govesb_inbound import verify_inbound_xml
        data = '<data>\n <esbBody><Gepg><X a="1">é &amp; b</X></Gepg></esbBody>\n</data>'
        with override_settings(ESB=self._esb()):
            body, verified, error = verify_inbound_xml(self._signed_by_esb(data))
            self.assertEqual((body, verified, error), ('<Gepg><X a="1">é &amp; b</X></Gepg>', True, None))
            tampered = self._signed_by_esb(data).replace('é', 'e')
            self.assertEqual(verify_inbound_xml(tampered)[2], 'Invalid GovESB signature')
            self.assertEqual(verify_inbound_xml('<esbrequest><data></data></esbrequest>')[2],
                             'Missing GovESB signed envelope (data/signature)')
            self.assertTrue(verify_inbound_xml('not xml')[2].startswith('Invalid XML'))

    def test_xml_reply_shape_and_signature(self):
        from ellipticcurve import Ecdsa
        from ellipticcurve import Signature as EcSignature
        from coremis_app_integration.esb_client.envelope import raw_xml_element
        from coremis_app_integration.govesb_inbound import signed_reply_xml
        with override_settings(ESB=self._esb()):
            text = signed_reply_xml(True, esb_body='<Ack><Code>7101</Code></Ack>')
            failure = signed_reply_xml(False, message='Unknown <id>')
        data = raw_xml_element(text, 'data')
        self.assertEqual(data, '<data><success>true</success><esbBody><Ack><Code>7101</Code></Ack></esbBody></data>')
        signature = text.split('<signature>')[1].split('</signature>')[0]
        self.assertTrue(Ecdsa.verify(data, EcSignature.fromBase64(signature), self.ours.publicKey()))
        self.assertIn('<message>Unknown &lt;id&gt;</message>', failure)

    def test_client_reads_a_signed_xml_reply(self):
        from types import SimpleNamespace
        from unittest import mock
        from coremis_app_integration.esb_client.client import ESBClient
        from coremis_app_integration.esb_client.signatures import SignatureService

        data = '<data><success>true</success><requestId>R9</requestId><esbBody><Ack>7101</Ack></esbBody></data>'
        client = ESBClient.__new__(ESBClient)
        client._settings = SimpleNamespace(verify_response_signature=True)
        client._signer = SignatureService(self.key_path, self.esb_pub)
        reply = client._parse_xml_response(mock.Mock(text=self._signed_by_esb(data).replace('esbrequest', 'esbresponse')))
        self.assertEqual((reply.ok, reply.signature_verified, reply.request_id, reply.esb_body, reply.success),
                         (True, True, 'R9', '<Ack>7101</Ack>', True))
        bad = client._parse_xml_response(mock.Mock(text=self._signed_by_esb(data).replace('R9', 'R8')))
        self.assertEqual((bad.ok, bad.error), (False, 'Invalid ESB response signature'))


class CountrywideHookLoginTest(SimpleTestCase):
    def _run(self, username):
        from unittest import mock
        from coremis_app_integration.rbac import countrywide
        user = mock.Mock(login_name=username)
        with mock.patch('core.models.InteractiveUser.objects') as objects, \
                mock.patch.object(countrywide, 'has_countrywide_role', return_value=True), \
                mock.patch.object(countrywide, 'grant_districts') as grant:
            objects.filter.return_value.first.return_value = user
            countrywide.on_user_after_mutation(
                None, mutation_class='UpdateUserMutation', data={'username': username},
                user=mock.Mock(id_for_audit=1), error_messages=[])
        return objects.filter.call_args.kwargs['login_name'], grant

    def test_long_login_is_looked_up_in_full(self):
        looked_up, grant = self._run('commanager2')
        self.assertEqual(looked_up, 'commanager2')
        grant.assert_called_once()

    def test_short_login_still_works(self):
        looked_up, grant = self._run('comtest1')
        self.assertEqual(looked_up, 'comtest1')
        grant.assert_called_once()


class ArchiveRightsCatalogueTest(SimpleTestCase):
    def test_roles_seeing_pssn_archive_also_see_rm4(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        for name, role in ROLE_CATALOGUE.items():
            rights = set(role['rights'])
            self.assertEqual(260001 in rights, 260051 in rights, name)
            self.assertEqual(260011 in rights, 260061 in rights, name)


class InternalAuditorCatalogueTest(SimpleTestCase):
    def test_runs_pre_audit_but_signs_prepares_and_releases_nothing(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        rights = set(ROLE_CATALOGUE['Internal Auditor']['rights'])
        self.assertTrue({270201, 270202} <= rights)
        self.assertFalse(rights & {270302, 270303, 270304, 270305, 200002, 200003, 202002})

    def test_only_the_dia_and_iam_titles_clear_disbursements(self):
        from access_request.title_profiles import TITLE_PROFILES

        clearing = {code for code, _title, _group, roles in TITLE_PROFILES if 'Disbursement Signer - DIA' in roles}
        self.assertEqual(clearing, {'DIA', 'IAM'})

    def test_full_account_numbers_only_for_the_agreed_roles(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        full = {name for name, role in ROLE_CATALOGUE.items() if 900101 in role['rights']}
        self.assertEqual(full, {'Internal Auditor', 'E-Payment Officer', 'PAA Facilitator', 'TMO', 'TMU Reviewer',
                                'PCT Officer', 'PCT Manager', 'E-Payment Coordinator', 'PSSN Coordinator'})

    def test_the_e_payment_officer_clears_partial_name_matches(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        self.assertIn(270102, ROLE_CATALOGUE['E-Payment Officer']['rights'])

    def test_only_the_auditor_runs_pre_audit(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        runners = {name for name, role in ROLE_CATALOGUE.items() if 270201 in role['rights']}
        self.assertEqual(runners, {'Internal Auditor'})


class NotificationRightsCatalogueTest(SimpleTestCase):
    def test_every_role_has_the_bell(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        for name, role in ROLE_CATALOGUE.items():
            self.assertTrue({280001, 280002, 280003} <= set(role['rights']), name)


class AcceptedStatusTest(SimpleTestCase):
    def _parse(self, status):
        from types import SimpleNamespace
        from coremis_app_integration.esb_client.client import DataFormat, ESBClient
        http = SimpleNamespace(status_code=status, text='{"data": {"success": true}}',
                               json=lambda: {'data': {'success': True}})
        fake = SimpleNamespace(_settings=SimpleNamespace(verify_response_signature=False))
        return ESBClient._parse_response(fake, http, DataFormat.JSON)

    def test_202_from_the_provider_is_ok(self):
        r = self._parse(202)
        self.assertEqual((r.ok, r.status_code), (True, 202))

    def test_other_statuses_are_not_ok(self):
        self.assertFalse(self._parse(403).ok)


class TmuStaffCatalogueTest(SimpleTestCase):
    def test_every_tmu_staff_role_reads_training_and_communications(self):
        from coremis_app_integration.rbac.catalogue import (
            COMMS_READ, COUNTRYWIDE_ROLE_NAME, FIELD_ROLE_NAMES, ROLE_CATALOGUE, TRAINING_READ)

        reads = set(TRAINING_READ + COMMS_READ)
        for name, role in ROLE_CATALOGUE.items():
            if name in FIELD_ROLE_NAMES or name == COUNTRYWIDE_ROLE_NAME:
                continue
            self.assertTrue(reads <= set(role['rights']), name)

    def test_only_the_owners_change_training_and_communications(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        training = {name for name, role in ROLE_CATALOGUE.items() if 210102 in role['rights']}
        comms = {name for name, role in ROLE_CATALOGUE.items() if 220102 in role['rights']}
        self.assertEqual(training, {'PCT Officer', 'PCT Manager', 'PSSN Coordinator'})
        self.assertEqual(comms, {'Communications Officer', 'PSSN Coordinator'})

    def test_pct_officer_gives_the_hq_approval(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        self.assertTrue({290503, 271001, 271003} <= set(ROLE_CATALOGUE['PCT Officer']['rights']))

    def test_pct_roles_open_the_case_and_registry_reports(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        for role in ('PCT Officer', 'PCT Manager', 'Reports Viewer'):
            self.assertTrue({290601, 180011} <= set(ROLE_CATALOGUE[role]['rights']), role)

    def test_only_the_pct_officer_gives_the_hq_approval_of_household_changes(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        holders = {name for name, role in ROLE_CATALOGUE.items() if 290503 in role['rights']}
        self.assertEqual(holders, {'PCT Officer'})

    def test_only_the_e_payment_officer_gives_the_hq_approval_of_account_changes(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        holders = {name for name, role in ROLE_CATALOGUE.items() if 290505 in role['rights']}
        self.assertEqual(holders, {'E-Payment Officer'})

    def test_finance_works_tasks_but_no_business_role_manages_them(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        self.assertTrue({191001, 191003} <= set(ROLE_CATALOGUE['E-Payment Coordinator']['rights']))
        managers = {name for name, role in ROLE_CATALOGUE.items()
                    if set(role['rights']) & {190002, 190003, 190004, 191002, 191004}}
        self.assertEqual(managers, set())


class EpaymentUnitCatalogueTest(SimpleTestCase):
    def test_the_e_payment_unit_sees_its_screens(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        self.assertTrue({270401, 270801, 270501, 270903} <= set(ROLE_CATALOGUE['E-Payment Officer']['rights']))
        for name in ('E-Payment Coordinator', 'Payment Approver'):
            self.assertIn(270501, ROLE_CATALOGUE[name]['rights'], name)

    def test_payment_approver_no_longer_decides_matches_or_household_updates(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        self.assertFalse({270102, 290502} & set(ROLE_CATALOGUE['Payment Approver']['rights']))


class PctUnitCatalogueTest(SimpleTestCase):
    def test_pct_roles_see_what_their_work_needs(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        officer = set(ROLE_CATALOGUE['PCT Officer']['rights'])
        manager = set(ROLE_CATALOGUE['PCT Manager']['rights'])
        self.assertTrue({200001, 202001, 270202, 270501, 270801, 251602, 260001, 270401, 270402} <= officer)
        self.assertTrue({271001, 270202, 270501, 260001, 290501, 290205, 270401, 270402, 270403} <= manager)
        self.assertNotIn(270403, officer)


class GrievanceUnitCatalogueTest(SimpleTestCase):
    def test_only_the_manager_deletes_and_both_can_investigate(self):
        from coremis_app_integration.rbac.catalogue import GRM_INVESTIGATE, ROLE_CATALOGUE

        officer = set(ROLE_CATALOGUE['Grievance Officer']['rights'])
        manager = set(ROLE_CATALOGUE['Grievance Manager']['rights'])
        self.assertNotIn(127003, officer)
        self.assertIn(127003, manager)
        self.assertTrue(set(GRM_INVESTIGATE) <= officer and set(GRM_INVESTIGATE) <= manager)


class InternalAuditReadCatalogueTest(SimpleTestCase):
    def test_the_auditor_reads_settings_case_trail_archives_and_comments_but_changes_no_charges(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        rights = set(ROLE_CATALOGUE['Internal Auditor']['rights'])
        self.assertTrue({270001, 270801, 270901, 127004, 290501, 290205, 260001} <= rights)
        self.assertFalse(rights & {270702, 270902, 270903})


class SignerCatalogueTest(SimpleTestCase):
    def test_signers_see_the_context_of_what_they_sign(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        for name in ('Disbursement Signer - DIA', 'Disbursement Signer - Director of Programs',
                     'Disbursement Signer - Executive Director', 'Disbursement Signer - DFA'):
            self.assertTrue({270501, 270202, 271001} <= set(ROLE_CATALOGUE[name]['rights']), name)

    def test_directors_titles_do_not_tick_payment_approver(self):
        from access_request.title_profiles import TITLE_PROFILES

        titles = {code: roles for code, _title, _group, roles in TITLE_PROFILES}
        self.assertNotIn('Payment Approver', titles['ED'])
        self.assertNotIn('Payment Approver', titles['DFA'])


class MonitoringCatalogueTest(SimpleTestCase):
    def test_m_and_e_read_the_survey_dashboard_and_case_trail_and_change_nothing(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        for name in ('M&E Officer', 'M&E Manager'):
            rights = set(ROLE_CATALOGUE[name]['rights'])
            self.assertTrue({953101, 290501, 290205} <= rights, name)
            self.assertFalse(rights & {270702, 270902, 270903}, name)


class CommunicationsCatalogueTest(SimpleTestCase):
    def test_communications_roles_see_the_unified_calendar(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        for name in ('Communications Officer', 'Communications Manager'):
            self.assertIn(251602, ROLE_CATALOGUE[name]['rights'], name)


class DistrictRolesCatalogueTest(SimpleTestCase):
    def test_the_tmo_checks_but_makes_no_changes(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        rights = set(ROLE_CATALOGUE['TMO']['rights'])
        self.assertIn(290502, rights)
        self.assertFalse(rights & {290203, 290204, 290302, 159003, 180003, 101001})

    def test_district_staff_read_payment_reports_and_only_grievance_managers_delete(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        for name in ('TMO', 'PSSN Coordinator'):
            self.assertIn(270801, ROLE_CATALOGUE[name]['rights'], name)
        deleters = {name for name, role in ROLE_CATALOGUE.items() if 127003 in role['rights']}
        self.assertEqual(deleters, {'Grievance Manager'})

    def test_the_paa_facilitator_corrects_accounts(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        rights = set(ROLE_CATALOGUE['PAA Facilitator']['rights'])
        self.assertTrue({290205, 290203, 290204, 210101} <= rights)
        self.assertFalse(rights & {290502, 290503, 290505})


class RegistryImportCatalogueTest(SimpleTestCase):
    def test_only_pct_officer_and_manager_import_into_the_registry(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        importers = {name for name, role in ROLE_CATALOGUE.items() if {159002, 953002, 260021} & set(role['rights'])}
        self.assertEqual(importers, {'PCT Officer', 'PCT Manager'})

    def test_the_e_payment_officer_bulk_checks_accounts(self):
        from coremis_app_integration.rbac.catalogue import ROLE_CATALOGUE

        self.assertIn(270104, ROLE_CATALOGUE['E-Payment Officer']['rights'])
