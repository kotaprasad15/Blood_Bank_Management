
correct_content = """    <script>
        // Mobile navigation toggle
        const hamburger = document.querySelector('.hamburger');
        const navLinks = document.querySelector('.nav-links');

        if (hamburger) {
            hamburger.addEventListener('click', () => {
                navLinks.classList.toggle('active');
                hamburger.classList.toggle('active');
            });
        }
    </script>

    <!-- Edit Person Modal -->
    <div id="editPersonModal" class="modal">
        <div class="modal-content">
            <h2>Edit Person Details</h2>
            <form id="editPersonForm" class="registration-form" style="padding: 0; text-align: left;">
                <input type="hidden" id="editAadhar">

                <div class="form-group" style="margin-bottom: 15px;">
                    <label for="editName">Full Name</label>
                    <input type="text" id="editName" required>
                </div>

                <div class="form-group" style="margin-bottom: 15px;">
                    <label for="editDob">Date of Birth</label>
                    <input type="date" id="editDob" required>
                </div>

                <div class="form-group" style="margin-bottom: 15px;">
                    <label for="editGender">Gender</label>
                    <select id="editGender" required>
                        <option value="M">Male</option>
                        <option value="F">Female</option>
                        <option value="O">Other</option>
                    </select>
                </div>

                <div class="form-group" style="margin-bottom: 20px;">
                    <label for="editBloodGroup">Blood Group</label>
                    <select id="editBloodGroup" required>
                        <option value="A+">A+</option>
                        <option value="A-">A-</option>
                        <option value="B+">B+</option>
                        <option value="B-">B-</option>
                        <option value="AB+">AB+</option>
                        <option value="AB-">AB-</option>
                        <option value="O+">O+</option>
                        <option value="O-">O-</option>
                    </select>
                </div>

                <div class="modal-actions">
                    <button type="button" class="btn btn-outline" onclick="closeModal()">Cancel</button>
                    <button type="submit" class="btn btn-primary">Save Changes</button>
                </div>
            </form>
        </div>
    </div>

    <script>
        // Edit Person Logic
        const modal = document.getElementById('editPersonModal');
        const editForm = document.getElementById('editPersonForm');

        function editPerson(btn) {
            const person = JSON.parse(btn.getAttribute('data-person'));

            document.getElementById('editAadhar').value = person.aadhar;
            document.getElementById('editName').value = person.name;

            let dob = person.dob;
            if (dob) {
                const dateObj = new Date(dob);
                if (!isNaN(dateObj.getTime())) {
                    dob = dateObj.toISOString().split('T')[0];
                }
            }
            document.getElementById('editDob').value = dob;

            document.getElementById('editGender').value = person.gender;
            document.getElementById('editBloodGroup').value = person.bloodType;

            modal.style.display = 'flex';
        }

        function closeModal() {
            modal.style.display = 'none';
        }

        // Close modal when clicking outside
        window.onclick = function (event) {
            if (event.target == modal) {
                closeModal();
            }
        }

        editForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            const aadhar = document.getElementById('editAadhar').value;
            const data = {
                name: document.getElementById('editName').value,
                dob: document.getElementById('editDob').value,
                gender: document.getElementById('editGender').value,
                bloodType: document.getElementById('editBloodGroup').value
            };

            try {
                const response = await fetch(`/update_person/${aadhar}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (response.ok) {
                    alert(result.message);
                    closeModal();
                    document.getElementById('totalPersonsBtn').click(); // Refresh table
                } else {
                    alert('Error: ' + result.error);
                }
            } catch (error) {
                console.error('Error:', error);
                alert('An error occurred while updating details.');
            }
        });
    </script>
</body>
</html>
"""

file_path = 'templates/details.html'
with open(file_path, 'r') as f:
    lines = f.readlines()

# Keep lines 0 to 243 (inclusive, so up to index 243, which is line 244)
# Line 244 is empty. Line 245 is <script>.
# We want to replace from line 245 onwards.
# Index 244 is line 245.

new_lines = lines[:244]
new_lines.append(correct_content)

with open(file_path, 'w') as f:
    f.writelines(new_lines)

print("Fixed details.html structure")
