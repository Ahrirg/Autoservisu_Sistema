from django import forms

# Form control classes (theme/static_src/src/styles.css), keyed by Django widget type.
WIDGET_CLASSES = {
    forms.CheckboxInput: "checkbox",
    forms.CheckboxSelectMultiple: "checkbox",
    forms.RadioSelect: "radio",
    forms.Select: "select",
    forms.Textarea: "textarea",
}
INPUT_CLASS = "input"
# Django 6.1's default blank choice is the English "- Select an option -".
BLANK_CHOICE_LABEL = "- Pasirinkite -"


class StyledFormMixin(forms.BaseForm):
    """Give every widget its CSS class (markup lives in partials/form_fields)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            css = next(
                (c for w, c in WIDGET_CLASSES.items() if isinstance(widget, w)),
                INPUT_CLASS,
            )
            widget.attrs["class"] = css
            if isinstance(field, forms.ModelChoiceField):
                if field.empty_label is not None:
                    field.empty_label = BLANK_CHOICE_LABEL
            elif isinstance(field, forms.ChoiceField):
                choices = list(field.choices)
                if choices and choices[0][0] == "":
                    choices[0] = ("", BLANK_CHOICE_LABEL)
                    field.choices = choices

    def full_clean(self):
        super().full_clean()
        for name in self.errors:
            if name in self.fields:
                # styles.css colours invalid controls by [aria-invalid="true"]
                self.fields[name].widget.attrs["aria-invalid"] = "true"


# Senas pavadinimas – juo dar remiasi kitų narių formos.
CarbonFormMixin = StyledFormMixin


class DateInput(forms.DateInput):
    input_type = "date"


class TimeInput(forms.TimeInput):
    input_type = "time"
