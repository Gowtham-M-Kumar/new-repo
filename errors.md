
If You are generating a Django template (.html) file.

STRICT RULES (must follow all):

1. DO NOT place {% if %}, {% elif %}, {% else %}, {% endif %} inside HTML attributes.
   ❌ <option {% if x %}selected{% endif %}>
   ✅ Use full block structure instead.

2. DO NOT use {% else %} inside a {% for %} loop except for {% empty %}.
   - If conditional logic is needed, use only {% if %} and {% elif %}.

3. DO NOT nest {% if %} blocks.
   - At most ONE {% if %} per element.
   - Prefer {% elif %} or move logic outside.

4. DO NOT use complex boolean logic (and/or/not) in templates.
   - Move all logic to the Django view.
   - Use simple variable comparison only.

5. Prefer {% with %} blocks to simplify logic:
   {% with selected=value1|default:value2 %}
      ...
   {% endwith %}

6. Django templates must be "dumb":
   - No calculations
   - No conditions spanning multiple lines
   - No stringformat filters inside conditions unless unavoidable

7. ALWAYS format conditionals as multi-line blocks:
   ❌ {% if x %}selected{% endif %}
   ✅
      {% if x %}
        selected
      {% endif %}

8. NEVER split template tags across lines.
   - Each tag must start and end on the same line.

9. Validate that every {% if %} has a matching {% endif %}
   and every {% for %} has a matching {% endfor %}.

10. Output ONLY the final Django template code.
    - No explanations
    - No markdown
    - No comments about rules


⸻

🔒 OPTIONAL (STRONGER MODE)

If the template is complex, add this line at the top:

If any logic is required to determine selected/checked/default values,
ASK ME to move it to views.py instead of guessing.


⸻

🧠 WHY THIS PROMPT WORKS

Problem	Solved by
{% else %} inside {% for %}	Rule #2
Inline {% if %} in attributes	Rule #1 & #7
Boolean chaos	Rule #4
Nested ifs	Rule #3
Broken tags	Rule #8 & #9


⸻

✅ RESULT YOU’LL SEE
	•	No more TemplateSyntaxError
	•	Clean Django 6 compatible templates
	•	Antigravity generates safe, boring, correct HTML
	•	You spend time building features, not debugging syntax

⸻

🧩 BONUS: Ultra-Safe Variant (for selects & checkboxes)

If you’re generating <select> or <input checked>:

Add this line:

For select/checkbox fields, generate TWO separate elements using {% if %} blocks,
instead of conditional attributes.

Example Antigravity will produce:

{% if is_selected %}
<option selected>Item</option>
{% else %}
<option>Item</option>
{% endif %}


⸻
