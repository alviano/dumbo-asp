"""The catalogue of the core templates: listing by topic, search, and full description."""
import dataclasses
import re
from typing import TYPE_CHECKING, Any, ClassVar

from dumbo_asp.primitives.core_template_families import FAMILIES, FAMILY_REPRESENTATIVE_ARITY
from dumbo_asp.utils import typechecked

if TYPE_CHECKING:
    from dumbo_asp.primitives.templates import Template


@dataclasses.dataclass(frozen=True)
class CatalogueEntry:
    """One entry of the catalogue: a template, or a family of arity variants of a template."""
    name: str
    topic: str
    description: str
    interface: tuple["Template.PredicateInfo", ...]
    example: str
    templates: tuple[str, ...]
    guaranteed: str | None = None
    family_arity: int | None = None
    theories: tuple[str, ...] = ()

    @property
    def summary(self) -> str:
        match = re.match(r"(.+?\.)(?=\s+[A-Z]|\s*$)", self.description, re.DOTALL)
        return (match.group(1) if match else self.description).replace('\n', ' ')

    def short_summary(self, max_length: int = 100) -> str:
        summary = self.summary
        if len(summary) <= max_length:
            return summary
        return summary[:max_length - 1].rsplit(' ', 1)[0].rstrip(',;:') + "…"

    def interface_str(self, role: str, *, with_descriptions: bool = False) -> str:
        res = []
        for predicate in self.interface:
            if predicate.role != role:
                continue
            arity = "N" if self.family_arity is not None and predicate.arity == self.family_arity else \
                str(predicate.arity)
            text = f"{predicate.name}/{arity}"
            if with_descriptions and predicate.description:
                text += f" ({predicate.description})"
            elif predicate.arguments:
                text = predicate.signature
            if predicate.optional and not with_descriptions:
                text += " (optional)"
            res.append(text)
        return ', '.join(res) if res else "-"


@typechecked
class TemplateCatalogue:
    """The catalogue of the core templates (a base class of `Template`)."""

    if TYPE_CHECKING:  # provided by Template
        TOPICS: ClassVar[tuple[str, ...]]

        @staticmethod
        def core_template(name: str) -> Any: ...

        @staticmethod
        def is_core_template(name: str) -> bool: ...

        @staticmethod
        def core_template_names() -> tuple[str, ...]: ...

    @classmethod
    def _family_of(cls, name: str) -> tuple[str, bool] | None:
        """The family name of a template generated for several arities, and whether it is the representative."""
        match = re.fullmatch(r"@dumbo/collect argument (\d+) of (\d+)", name)
        if match:
            return "@dumbo/collect argument I of N", (match.group(1), match.group(2)) == (
                "1", str(FAMILY_REPRESENTATIVE_ARITY))
        match = re.fullmatch(r"(.*) \(arity (\d+)\)", name)
        if match and f"{match.group(1)} (arity N)" in FAMILIES:
            return f"{match.group(1)} (arity N)", match.group(2) == str(FAMILY_REPRESENTATIVE_ARITY)
        return None

    @classmethod
    def catalogue_entries(cls, topic: str | None = None) -> tuple["CatalogueEntry", ...]:
        """The core templates, grouped by topic: arity variants form one entry, and `guaranteed` variants are
        reported in the entry of their base template."""
        cls.core_template_names()
        names = cls.core_template_names()
        members: dict[str, list[str]] = {}
        representatives = {}
        for name in names:
            if name.endswith(" guaranteed") and cls.is_core_template(name[:-len(" guaranteed")]):
                continue
            family = cls._family_of(name)
            key = family[0] if family else name
            members.setdefault(key, []).append(name)
            if family is None or family[1]:
                representatives[key] = name

        entries = []
        for key, family_members in members.items():
            representative = cls.core_template(representatives[key])
            guaranteed = f"{key} guaranteed"
            entries.append(CatalogueEntry(
                name=key,
                topic=representative.metadata.topic,
                description=FAMILIES.get(key, representative.documentation).replace('\n', ' '),
                interface=representative.metadata.interface,
                example=representative.metadata.example,
                templates=tuple(family_members),
                guaranteed=guaranteed if cls.is_core_template(guaranteed) else None,
                family_arity=FAMILY_REPRESENTATIVE_ARITY if key in FAMILIES else None,
                theories=representative.theories,
            ))
        order = {value: index for index, value in enumerate(cls.TOPICS)}
        entries.sort(key=lambda entry: order.get(entry.topic, len(order)))
        if topic is not None:
            entries = [entry for entry in entries if entry.topic.lower() == topic.lower()]
        return tuple(entries)

    @classmethod
    def catalogue(cls, topic: str | None = None) -> str:
        """A compact listing of the core templates by topic: one line (name and summary) per entry."""
        res = []
        current_topic = None
        for entry in cls.catalogue_entries(topic):
            if entry.topic != current_topic:
                current_topic = entry.topic
                res.append(f"# {current_topic}")
            line = f"- {entry.name}: {entry.short_summary()}"
            if entry.guaranteed:
                line += " (also: guaranteed)"
            res.append(line)
        return '\n'.join(res)

    @classmethod
    def _words(cls, text: str) -> list[str]:
        return [word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in cls._STOP_WORDS]

    _STOP_WORDS = frozenset("a an and are as at be by e for from g i if in is it n of on or that the their this "
                             "to with".split())

    @classmethod
    def _word_match(cls, query_word: str, word: str) -> bool:
        if query_word == word:
            return True
        if len(query_word) >= 3 and word.startswith(query_word):
            return True
        if len(word) >= 4 and query_word.startswith(word):
            return True
        common = 0
        for a, b in zip(query_word, word, strict=False):  # common prefix
            if a != b:
                break
            common += 1
        return common >= 6

    @classmethod
    def search_entries(cls, query: str = "", *, topic: str | None = None,
                       limit: int = 10) -> tuple["CatalogueEntry", ...]:
        """The best catalogue entries for the words of the query (and the topic, if given)."""
        entries = cls.catalogue_entries(topic)
        query_words = cls._words(query)
        if not query_words:
            return entries[:limit]
        scored = []
        for index, entry in enumerate(entries):
            fields = (
                (4, cls._words(entry.name.removeprefix("@dumbo/"))),
                (3, cls._words(entry.topic)),
                (1, cls._words(entry.description + " " + ' '.join(
                    f"{predicate.name} {predicate.description}" for predicate in entry.interface))),
            )
            score = 0
            for query_word in query_words:
                score += max((weight for weight, words in fields
                              if any(cls._word_match(query_word, word) for word in words)), default=0)
            if score > 0:
                scored.append((-score, index, entry))
        scored.sort(key=lambda item: item[:2])
        return tuple(entry for _, _, entry in scored[:limit])

    @classmethod
    def format_entry(cls, entry: "CatalogueEntry", *, with_descriptions: bool = False,
                     max_summary_length: int = 100) -> str:
        lines = [f"{entry.name}: {entry.short_summary(max_summary_length)}",
                 f"  in {entry.interface_str('input', with_descriptions=with_descriptions)}"
                 f"; out {entry.interface_str('output', with_descriptions=with_descriptions)}"
                 + (f"; variables {entry.interface_str('variable', with_descriptions=with_descriptions)}"
                    if any(predicate.role == "variable" for predicate in entry.interface) else "")
                 + (f"; theory {', '.join(entry.theories)}" if entry.theories else "")]
        lines.extend(f"  {line}" for line in entry.example.split('\n') if line.startswith("__apply_template__"))
        if entry.guaranteed:
            lines.append("  also: guaranteed")
        return '\n'.join(lines)

    @classmethod
    def search(cls, query: str = "", *, topic: str | None = None, limit: int = 10, max_chars: int = 2000) -> str:
        """The best catalogue entries for the query, with interface and example call, compact enough for a prompt.

        Entries are added in order of relevance while the text stays within `max_chars` (the first is always shown).
        Use `Template.describe(name)` for the full metadata of an entry.
        """
        res: list[str] = []
        length = 0
        for entry in cls.search_entries(query, topic=topic, limit=limit):
            text = cls.format_entry(entry)
            if res and length + 1 + len(text) > max_chars:
                break
            res.append(text)
            length += len(text) + (1 if len(res) > 1 else 0)
        return '\n'.join(res)

    @classmethod
    def describe(cls, name: str) -> str:
        """Full metadata of a core template, or of a catalogue entry: description, interface, example and tests."""
        cls.core_template_names()
        entry = next((entry for entry in cls.catalogue_entries()
                      if name in (entry.name, entry.guaranteed) or name in entry.templates), None)
        if entry is None:
            raise ValueError(f"Unknown template: {name}")
        if cls.is_core_template(name):
            template = cls.core_template(name)
            lines = [f"{name} [{entry.topic}]", template.documentation.replace('\n', ' ')]
        else:
            template = cls.core_template(next(member for member in entry.templates
                                              if (cls._family_of(member) or ("", False))[1]))
            lines = [f"{entry.name} [{entry.topic}]", entry.description,
                     f"Variants: {', '.join(entry.templates)}", f"Shown for: {template.name}"]
        if entry.guaranteed and name != entry.guaranteed:
            lines.append(f"Variant {entry.guaranteed!r}: same output, plus __debug__ atoms if the output is "
                         f"also derived outside the template.")
        if template.theories:
            lines.append(f"Theory: {', '.join(template.theories)}"
                         + (f" ({' '.join(template.theory_options)})" if template.theory_options else ""))
        if template.clingo_options:
            lines.append("Suggested clingo options: " + ', '.join(
                f"--{option}{'=' + value if value else ''} ({weight}@{priority})"
                for option, value, weight, priority in template.clingo_options))
        lines.append("Interface:")
        for predicate in template.metadata.interface:
            lines.append(f"  {predicate.role:8} {predicate}: {predicate.description}")
        lines.append("Example:")
        lines.extend(f"  {line}" for line in template.metadata.example.split('\n'))
        for test in template.metadata.tests:
            lines.append(f"Test {test.name!r}:" if test.name else "Test:")
            lines.extend(f"  {line}" for line in test.program.split('\n'))
        return '\n'.join(lines)
