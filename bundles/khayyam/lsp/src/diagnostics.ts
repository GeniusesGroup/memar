import type { Fault, RefusalReason } from "../../core/src/sr.ts";
import type { Finding } from "./inclusions.ts";
import type { UnboundName } from "./unbound-names.ts";

const SAYS: Record<RefusalReason, string> = {
  "unexpected-character":
    "a character the grammar has no form for; the dot of invocation is the only operator it has",
  "unterminated-string": "a quoted form that the line's break reached before its closing quote",
  "unterminated-block-comment": "a block comment with no closing marker",
  "declaration-form": "a form no declaration takes here",
  "missing-subtype": "a type with no subtype, and every `tp` states one",
  "keyword-as-identifier": "a reserved word used as a name",
  semicolon: "a semicolon, which separates nothing here: a declaration ends with its line",
  "scope-placement": "a `sc` outside a method body, which is this toolchain's own rule",
  "unbalanced-block": "a block with no closing brace",
  "unresolved-import": "a path with no file behind it",
  "name-not-declared": "a name the file behind the path does not declare",
  "unbound-type-name": "a type reference no declared or included name answers",
  "capsule-member-not-variable-type": "a Capsule member that does not resolve to a Variable Type",
  "abstraction-composition-not-abstraction": "an Abstraction composition entry that does not resolve to an Abstraction",
  "capsule-in-abstraction-signature": "a Capsule type used in an Abstraction-owned method signature",
  "unresolved-type-declaration": "a Type declaration whose inclusion chain does not resolve",
  "generic-arity": "a Type application with the wrong number of type arguments",
};

const COST: Record<Fault["extent"], string> = {
  line: "The rest of that line was not read",
  declaration: "That declaration was not read; the lines around it still were",
  file: "Nothing after it could be read",
};

function consequenceOf(fault: Fault): string {
  const cause = fault.because;
  if (cause === undefined) {
    return fault.text === "}"
      ? " It is a closing brace and no block is open, so it closes nothing."
      : "";
  }
  const cost = COST[cause.extent];
  const spoken = cost.charAt(0).toLowerCase() + cost.slice(1);
  return (
    ` It follows from the ${cause.reason} at line ${cause.line}: ${spoken},` +
    " and a brace went with it, so this closing brace has nothing left to close."
  );
}

export function diagnosticOf(fault: Fault): object {
  return {
    range: {
      start: { line: fault.line - 1, character: fault.column - 1 },
      end: { line: fault.line - 1, character: fault.column - 1 + fault.length },
    },
    severity: 1,
    code: fault.reason,
    source: "khayyam",
    message: `${fault.reason} at line ${fault.line}, column ${fault.column} — ${
      fault.text.trim() === "" ? "the line ends there" : `${JSON.stringify(fault.text)}: `
    }${SAYS[fault.reason]}.${consequenceOf(fault)} ${COST[fault.extent]}.`,
  };
}

export function compositionKindDiagnostic(reason: RefusalReason, line: number): object {
  return {
    range: {
      start: { line: line - 1, character: 0 },
      end: { line: line - 1, character: 1 },
    },
    severity: 1,
    code: reason,
    source: "khayyam",
    message: `${reason} at line ${line} — ${SAYS[reason]}.`,
  };
}

export function inclusionDiagnostic(finding: Finding): object {
  return {
    range: {
      start: { line: finding.line - 1, character: finding.character },
      end: { line: finding.line - 1, character: finding.character + finding.length },
    },
    severity: 1,
    code: finding.reason,
    source: "khayyam",
    message:
      `${finding.reason} at line ${finding.line} — ${finding.message}. ` +
      "Nothing else in this file is affected: every role and every definition is still " +
      "answered from what the file declared, because a role says what the file says and " +
      "not what the files behind its URIs confirm.",
  };
}

export function unboundNameDiagnostic(finding: UnboundName): object {
  return {
    range: {
      start: { line: finding.line - 1, character: finding.character },
      end: { line: finding.line - 1, character: finding.character + finding.length },
    },
    severity: 1,
    code: "unbound-type-name",
    source: "khayyam",
    message:
      `unbound-type-name at line ${finding.line} — "${finding.name}" is ` +
      `${SAYS["unbound-type-name"]}: nothing in this file declares it and no "in" declaration ` +
      "brings it in, so either its declaration stands in a file this one does not bring in, or " +
      "it was renamed in one place and not in the other. These are the names the compiler gate " +
      "refuses a unit over, so this is the toolchain's own reading and not this server's. " +
      "Nothing else in this file is affected: every role and every definition is still answered " +
      "from what the file declared.",
  };
}

export function refusalDiagnostic(why: string): object {
  return {
    range: { start: { line: 0, character: 0 }, end: { line: 0, character: 0 } },
    severity: 1,
    code: "text-document-sync",
    source: "khayyam",
    message:
      `the client sent a change this server cannot read: ${why}` +
      " The text this server holds is the one from the last change it could read, so every" +
      " fault and every role on it is about that text and not about the file on screen.",
  };
}
