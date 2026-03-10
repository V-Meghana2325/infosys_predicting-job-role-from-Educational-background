let selectedSkills = [];

function toggleSkill(button) {
    const skill = button.innerText;

    if (selectedSkills.includes(skill)) {
        selectedSkills = selectedSkills.filter(s => s !== skill);
        button.classList.remove("active");
    } else {
        selectedSkills.push(skill);
        button.classList.add("active");
    }

    document.getElementById("skillsInput").value = selectedSkills.join(",");
}