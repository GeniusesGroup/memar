#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
import argparse
import importlib.util
import sys
from pathlib import Path
from typing import Callable
from machine.console import fail
_m_conversation = import_module('modules-plugable.management.timeline.widgets.conversation.conversation')
Conversation = _m_conversation.Conversation
_m_latest = import_module('modules-plugable.management.timeline.widgets.conversation.get-latest.timeline_latest')
_m_errors = import_module('modules.management.timeline.errors.placement')
_m_bytes = import_module('modules.knowledge.text.errors.bytes')
_m_check = import_module('modules.knowledge.text.services.text_bytes_check')
_m_structure = import_module('modules.knowledge.text.errors.structure')
_m_task_files = import_module('modules-plugable.management.task.services.task_memory')
AUTHOR = _m_task_files.AUTHOR
read_facts = _m_task_files.read_facts
_m_task_id = import_module('modules-plugable.management.task.primitive.task_id')
TaskId = _m_task_id.TaskId
POST_COMMAND = 'post'
FIXED_KINDS = ('message',)


TEMPLATE_HOME = Path(__file__).resolve().parents[5] / 'knowledge' / 'documentation'


def template_home() -> Path:
    """Where the documentation module's templates are: beside this code in a checkout, else in the checkout the project is, because a release holds the code and none of the documents."""
    if TEMPLATE_HOME.is_dir():
        return TEMPLATE_HOME
    from machine.env_location import recorded_repo
    root = recorded_repo() or _m_memar_location.workspace_location(_m_memar_location.URI_Path(''))
    return root / 'modules-plugable' / 'knowledge' / 'documentation'


def template_kinds() -> tuple[str, ...]:
    found = []
    for declaration in sorted(template_home().glob('*/content_kinds.py')):
        spec = importlib.util.spec_from_file_location(f'content_kinds_{declaration.parent.name}', declaration)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if (declaration.parent / module.TEMPLATE).is_file():
            found.extend(module.KINDS)
    return tuple(found)
BYTE_REFUSALS = tuple(getattr(_m_bytes, name) for name in dir(_m_bytes) if name.startswith('Text_Error_Bytes_'))


def checked_kind(kind: str, project: Path | None) -> str:
    del project
    word = kind.strip()
    if word in FIXED_KINDS or word in template_kinds():
        return word
    fail(f'{word!r} is not a declared Content template; use --label for Labels')


def read_text(content_file: str | None, stdin=None) -> str:
    if content_file:
        try:
            return _m_check.decode_text(Path(content_file).read_bytes())
        except OSError as problem:
            fail(f'{content_file} cannot be read: {problem}')
    source = sys.stdin if stdin is None else stdin
    return _m_check.decode_text(source.buffer.read() if hasattr(source, 'buffer') else source.read().encode('utf-8'))


def checked_refs(values, timeline: str) -> tuple:
    found = []
    for value in values or ():
        held, separator, number = value.strip().rpartition(':')
        if (separator and not held.strip()) or not number.isascii() or not number.isdigit() or int(number) < 1:
            fail(f'the reference {value} is neither NUMBER nor TIMELINE:NUMBER with a number of one or more, so nothing was written')
        found.append(f'{held.strip() or timeline}:{int(number)}')
    return tuple(found)


def project_from_facts(value: str | None) -> Path | None:
    """Resolve the project fact as a registered name or an explicit folder path."""
    if not value or not value.strip():
        return None
    value = value.strip()
    project_find = import_module('modules.computer.software.services.project_find')
    project_path = import_module('modules.computer.software.primitive.project_path')
    if project_path.ProjectPath.written_like(value):
        return project_find.project_by_path(value)
    return project_find.project_by_name(value)


def post_text(timeline: str, kind: str, content_file: str | None, author: str | None, refs=(), provenance=None, labels=(), *, stdin=None, stdout=None) -> int:
    stdout = sys.stdout if stdout is None else stdout
    held = checked_refs(refs, timeline)
    facts = read_facts(timeline) or {}
    project = project_from_facts(facts.get('project'))
    files = _m_conversation.file_timeline(timeline, held, project=project)
    store = import_module('bundles.memar_adaptor.git.services.task_store')
    word = checked_kind(kind, project)
    services = import_module('modules.process.service.composition').process_services()
    content_type = import_module('modules.knowledge.content.content_type')
    _m_policy = import_module('modules-plugable.knowledge.label.widgets.ensure-allowed-label-kinds.ensure_allowed_label_kinds')
    _m_label_resolve = import_module('modules-plugable.knowledge.label.services.resolve-label-for-subject.resolve_label_for_subject')
    _m_label_attach = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service')
    _m_label_detach = import_module('modules-plugable.knowledge.label.services.detach-label-service.detach_label_service')
    resolve_service = services.get_by_id(_m_label_resolve.SERVICE_IDENTIFIER)
    policy_service = services.get_by_id(_m_policy.SERVICE_IDENTIFIER)
    label_service = services.get_by_id(_m_label_attach.SERVICE_IDENTIFIER)
    detach_service = services.get_by_id(_m_label_detach.SERVICE_IDENTIFIER)
    if labels and (policy_service is None or resolve_service is None or label_service is None or detach_service is None):
        fail('the Label domain policy, resolution, attachment, and detachment services are required to label Content')
    if labels:
        if not project:
            fail('a Content Label needs the named project so Label policy can be provisioned and checked before writing')
        policy_response, policy_error = policy_service.Invoke(_m_policy.Ensure_Allowed_Label_Kinds_Request(
            subject=content_type.CONTENT_TYPE_IDENTIFIER,
            project=project,
        ))
        if policy_error is not None:
            fail(str(policy_error))
        if policy_response is None:
            fail('Label policy provisioning returned neither a response nor an error')
    def resolve(word):
        request = _m_label_resolve.Label_Resolve_For_Subject_Request(
            subject=content_type.CONTENT_TYPE_IDENTIFIER,
            word=word,
            project=project,
        )
        response, error = resolve_service.Invoke(request)
        if error is not None:
            fail(str(error))
        return str(response.GetLabel())
    attach = lambda identifier, label: label_service.Invoke(thing=identifier, word=label, project=project)
    detach = lambda identifier, label: detach_service.Invoke(thing=identifier, word=label, project=project)
    try:
        text = read_text(content_file, stdin=stdin)
        number, _, found = _m_latest.read_latest(files, timeline, word)
        placed = Conversation().post(files, files, timeline, text, word, author or AUTHOR, number if found else 0, provenance=provenance, labels=tuple(labels), resolve_label=resolve, attach_label=attach, detach_label=detach)
    except _m_structure.Text_Error_Structure_Empty as problem:
        fail(f'the text is refused, so nothing was written: {problem}')
    except BYTE_REFUSALS as problem:
        fail(f'the text is refused, so nothing was written: {problem}')
    except _m_errors.Timeline_Error_SameContent:
        fail(f'the text is the same as content {number} of kind {word} in timeline {timeline}, so nothing was written; use that placement or post a different text')
    except _m_errors.Timeline_Error_Changed:
        fail(f'another content of kind {word} was placed in timeline {timeline} meanwhile, so nothing was written; post it again')
    except _m_errors.Timeline_Error_NotFound:
        fail(_m_conversation.not_found_reason(timeline))
    del store
    print(f'{timeline}  posted content {placed} of kind {word}', file=stdout)
    return placed


def describe(verbs) -> Callable[[argparse.Namespace], None]:
    poster = verbs.add_parser(POST_COMMAND, help='post a text to a timeline as a content of a kind', description=f"Post a text into timeline TIMELINE as a Content of template KIND and print its placement number. The text is checked for bytes and substance before writing. KIND is a declared Content template, such as plan, report, changelog, question, decision, assumption, anticipated-work, research, approval, or message. Act Labels such as implement belong on the Content Identifier with repeatable --label flags; they are not Content kinds and are never task labels or front matter. The text is read from --content-file, or from standard input when none is given. The placer defaults to the agent name '{AUTHOR}', never to a person. A placement is added and never written over: the current plan of a task is its latest content of kind plan, so to change it post a new one. When the text equals the latest content of the kind already placed, nothing is written and the call is refused, naming that placement. When another content of the kind is placed between the read and the write, nothing is written and the call is refused: post it again. A timeline in the old shape (fixed plan/report filenames) is refused and nothing is written to it.")
    poster.add_argument('--timeline', required=True, metavar='IDENTIFIER', help='the Identifier of the timeline; a task uses its own Identifier as its timeline')
    poster.add_argument('--kind', required=True, metavar='KIND', help='the Content template: message, a documentation template kind (plan, report, changelog, question, decision, assumption, anticipated-work, research), or a word the project declares')
    poster.add_argument('--label', dest='labels', action='append', default=None, metavar='LABEL', help='a Label attached to the new Content Identifier; repeat for more than one')
    poster.add_argument('--content-file', default=None, metavar='FILE', help='the file holding the text; standard input when not given')
    poster.add_argument('--author', default=None, metavar='USER_IDENTIFIER', help=f"who places the text; the agent name '{AUTHOR}' when not given")
    poster.add_argument('--refs', action='append', default=None, metavar='TIMELINE:NUMBER', help='a content this one refers to, written to its refs; TIMELINE:NUMBER, or only NUMBER for a content of this timeline; give the flag again for each reference')
    return run


def run(args: argparse.Namespace) -> None:
    context = getattr(args, 'context', None)
    post_text(
        args.timeline, args.kind, args.content_file, args.author, tuple(args.refs or ()),
        labels=tuple(args.labels or ()),
        stdin=None if context is None else context.stdin,
        stdout=None if context is None else context.stdout,
    )
