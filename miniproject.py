import numpy as np

class Employee:
    """Employee class representing individual employee with OOP concepts"""

    def __init__(self, emp_id, name, department, salary):
        self.emp_id = emp_id
        self.name = name
        self.department = department
        self.salary = salary
        self._validate_employee()

    def _validate_employee(self):
        """Validate employee data using exception handling"""
        if not isinstance(self.emp_id, int) or self.emp_id <= 0:
            raise ValueError("Employee ID must be a positive integer")
        if not isinstance(self.name, str) or len(self.name.strip()) == 0:
            raise ValueError("Name cannot be empty")
        if not isinstance(self.department, str) or len(self.department.strip()) == 0:
            raise ValueError("Department cannot be empty")
        if not isinstance(self.salary, (int, float)) or self.salary <= 0:
            raise ValueError("Salary must be a positive number")

    def apply_increment(self, percentage):
        """Apply salary increment with validation"""
        if not isinstance(percentage, (int, float)) or percentage < 0:
            raise ValueError("Increment percentage must be non-negative")
        self.salary = self.salary * (1 + percentage / 100)
        return self.salary

    def to_dict(self):
        """Convert employee to dictionary for storage"""
        return {
            'emp_id': self.emp_id,
            'name': self.name,
            'department': self.department,
            'salary': round(self.salary, 2)
        }

    @classmethod
    def from_dict(cls, data):
        """Create employee from dictionary"""
        return cls(data['emp_id'], data['name'], data['department'], data['salary'])

    def __str__(self):
        return f"Employee(ID: {self.emp_id}, Name: {self.name}, Dept: {self.department}, Salary: ${self.salary:,.2f})"

    def __repr__(self):
        return self.__str__()


class PayrollSystem:
    """Main Payroll Management System with NumPy integration"""

    def __init__(self, filename="employees.txt"):
        self.filename = filename
        self.employees = []
        self._load_from_file()

    def add_employee(self, emp_id, name, department, salary):
        """Add new employee with validation"""
        try:
           
            for emp in self.employees:
                if emp.emp_id == emp_id:
                    raise ValueError(f"Employee with ID {emp_id} already exists")

            employee = Employee(emp_id, name, department, salary)
            self.employees.append(employee)
            self._save_to_file()
            print(f"✓ Employee {name} added successfully!")
            return employee
        except ValueError as e:
            print(f"✗ Error adding employee: {e}")
            return None

    def remove_employee(self, emp_id):
        """Remove employee by ID"""
        try:
            for i, emp in enumerate(self.employees):
                if emp.emp_id == emp_id:
                    removed = self.employees.pop(i)
                    self._save_to_file()
                    print(f"✓ Employee {removed.name} removed successfully!")
                    return removed
            raise ValueError(f"Employee with ID {emp_id} not found")
        except ValueError as e:
            print(f"✗ Error removing employee: {e}")
            return None

    def get_employee(self, emp_id):
        """Get employee by ID"""
        for emp in self.employees:
            if emp.emp_id == emp_id:
                return emp
        return None

    def get_all_employees(self):
        """Return all employees"""
        return self.employees.copy()

    def get_salary_array(self):
        """Get salaries as numpy array for numerical operations"""
        return np.array([emp.salary for emp in self.employees])

    def get_department_matrix(self):
        """Create department-wise salary matrix for operations"""
        departments = self._get_unique_departments()
        matrix = []
        for dept in departments:
            salaries = [emp.salary for emp in self.employees if emp.department == dept]
            if salaries:
                matrix.append(salaries)
        
        max_len = max(len(row) for row in matrix) if matrix else 0
        padded_matrix = [row + [0] * (max_len - len(row)) for row in matrix]
        return np.array(padded_matrix)

    def _get_unique_departments(self):
        """Get unique department names"""
        departments = []
        for emp in self.employees:
            if emp.department not in departments:
                departments.append(emp.department)
        return departments

    def calculate_salary_statistics(self):
        """Calculate comprehensive salary statistics using NumPy"""
        if not self.employees:
            return {"error": "No employees in the system"}

        salaries = self.get_salary_array()

        stats = {
            "mean": np.mean(salaries),
            "median": np.median(salaries),
            "std_dev": np.std(salaries),
            "highest": np.max(salaries),
            "lowest": np.min(salaries),
            "total": np.sum(salaries),
            "count": len(salaries),
            "quartiles": np.percentile(salaries, [25, 50, 75])
        }
        return stats

    def apply_department_increment(self, department, percentage):
        """Apply increment to all employees in a department using broadcasting"""
        try:
            employees_to_update = []
            for emp in self.employees:
                if emp.department == department:
                    employees_to_update.append(emp)

            if not employees_to_update:
                raise ValueError(f"No employees found in department: {department}")

            salaries = np.array([emp.salary for emp in employees_to_update])
            updated_salaries = salaries * (1 + percentage / 100)

           
            for emp, new_salary in zip(employees_to_update, updated_salaries):
                emp.salary = round(new_salary, 2)

            self._save_to_file()
            print(f"✓ Applied {percentage}% increment to {len(employees_to_update)} employees in {department}")
            return updated_salaries
        except ValueError as e:
            print(f"✗ Error applying increment: {e}")
            return None

    def filter_by_salary(self, min_salary, max_salary):
        """Filter employees by salary range using boolean indexing"""
        if min_salary > max_salary:
            raise ValueError("Minimum salary cannot be greater than maximum salary")

        salaries = self.get_salary_array()
        if len(salaries) == 0:
            return []

       
        mask = (salaries >= min_salary) & (salaries <= max_salary)
        filtered_indices = np.where(mask)[0]

        filtered_employees = []
        for i in filtered_indices:
            filtered_employees.append(self.employees[i])
        return filtered_employees

    def generate_sample_employees(self):
        """Generate a sample employee dataset for testing"""
        sample_data = [
            (101, "John Smith", "Engineering", 75000),
            (102, "Sarah Johnson", "Sales", 68000),
            (103, "Michael Brown", "Marketing", 62000),
            (104, "Lisa Garcia", "Engineering", 82000),
            (105, "David Williams", "Finance", 71000),
            (106, "Emma Davis", "HR", 58000),
            (107, "Robert Miller", "IT", 79000),
            (108, "Maria Rodriguez", "Operations", 64000),
            (109, "James Wilson", "Sales", 72000),
            (110, "Patricia Anderson", "Marketing", 61000)
        ]

        for emp_id, name, department, salary in sample_data:
            self.add_employee(emp_id, name, department, salary)

        print(f"✓ Generated {len(sample_data)} sample employees")

    def _save_to_file(self):
        """Save employees to text file"""
        try:
            with open(self.filename, 'w') as f:
                f.write("Employee Payroll Data\n")
                f.write("=" * 50 + "\n")
                f.write(f"Total Employees: {len(self.employees)}\n")
                f.write("=" * 50 + "\n\n")

                for emp in self.employees:
                    f.write(f"ID: {emp.emp_id}\n")
                    f.write(f"Name: {emp.name}\n")
                    f.write(f"Department: {emp.department}\n")
                    f.write(f"Salary: ${emp.salary:,.2f}\n")
                    f.write("-" * 30 + "\n")
        except Exception as e:
            print(f"✗ Error saving to file: {e}")

    def _load_from_file(self):
        """Load employees from text file"""
        try:
            with open(self.filename, 'r') as f:
                content = f.read()
               
                print(f"✓ Loaded data from {self.filename}")
        except FileNotFoundError:
            print(f"ℹ️ No existing data file found. Starting fresh.")
        except Exception as e:
            print(f"✗ Error loading from file: {e}")
            self.employees = []

    def display_employees(self):
        """Display all employees in a formatted table"""
        if not self.employees:
            print("No employees in the system")
            return

        print("\n" + "=" * 80)
        print(f"{'ID':<8} {'Name':<20} {'Department':<15} {'Salary':>15}")
        print("-" * 80)
        for emp in self.employees:
            print(f"{emp.emp_id:<8} {emp.name:<20} {emp.department:<15} ${emp.salary:>14,.2f}")
        print("=" * 80)

    def display_statistics(self):
        """Display salary statistics in a formatted way"""
        stats = self.calculate_salary_statistics()
        if "error" in stats:
            print(f"✗ {stats['error']}")
            return

        print("\n📊 SALARY STATISTICS")
        print("=" * 50)
        print(f"Total Employees: {stats['count']}")
        print(f"Total Payroll: ${stats['total']:,.2f}")
        print(f"Average Salary: ${stats['mean']:,.2f}")
        print(f"Median Salary: ${stats['median']:,.2f}")
        print(f"Standard Deviation: ${stats['std_dev']:,.2f}")
        print(f"Highest Salary: ${stats['highest']:,.2f}")
        print(f"Lowest Salary: ${stats['lowest']:,.2f}")
        print(f"Quartiles: Q1=${stats['quartiles'][0]:,.2f}, Q2=${stats['quartiles'][1]:,.2f}, Q3=${stats['quartiles'][2]:,.2f}")
        print("=" * 50)

    def display_department_analytics(self):
        """Display department-wise analytics using matrix operations"""
        if not self.employees:
            print("No employees in the system")
            return

        dept_matrix = self.get_department_matrix()
        departments = self._get_unique_departments()

        print("\n🏢 DEPARTMENT-WISE ANALYTICS")
        print("=" * 70)

        for i, dept in enumerate(departments):
            if i < dept_matrix.shape[0]:
                dept_salaries = dept_matrix[i][dept_matrix[i] > 0]  
                if len(dept_salaries) > 0:
                    print(f"\n📌 {dept}:")
                    print(f"   Employees: {len(dept_salaries)}")
                    print(f"   Total: ${np.sum(dept_salaries):,.2f}")
                    print(f"   Average: ${np.mean(dept_salaries):,.2f}")
                    print(f"   Std Dev: ${np.std(dept_salaries):,.2f}")
                    print(f"   Range: ${np.min(dept_salaries):,.2f} - ${np.max(dept_salaries):,.2f}")


def get_valid_input(prompt, input_type="string", min_val=None, max_val=None):
    """Helper function to get validated user input"""
    while True:
        try:
            value = input(prompt)

            if input_type == "int":
                value = int(value)
                if min_val is not None and value < min_val:
                    print(f"✗ Value must be at least {min_val}")
                    continue
                if max_val is not None and value > max_val:
                    print(f"✗ Value must be at most {max_val}")
                    continue
                return value

            elif input_type == "float":
                value = float(value)
                if min_val is not None and value < min_val:
                    print(f"✗ Value must be at least {min_val}")
                    continue
                if max_val is not None and value > max_val:
                    print(f"✗ Value must be at most {max_val}")
                    continue
                return value

            elif input_type == "string":
                if min_val is not None and len(value.strip()) < min_val:
                    print(f"✗ Input must be at least {min_val} characters")
                    continue
                if value.strip() == "":
                    print("✗ Input cannot be empty")
                    continue
                return value.strip()

            elif input_type == "choice":
                if value.lower() in [str(choice).lower() for choice in min_val]:
                    return value
                print(f"✗ Invalid choice. Please choose from: {min_val}")
                continue

        except ValueError:
            print(f"✗ Invalid input format. Please enter a valid {input_type}")
            continue


def main_menu():
    """Display main menu and handle user choices"""
    payroll = PayrollSystem("employee_data.txt")

    while True:
        print("\n" + "=" * 70)
        print("🏢 EMPLOYEE PAYROLL & WORKFORCE ANALYTICS SYSTEM")
        print("=" * 70)
        print("\n📋 MAIN MENU:")
        print("  1. Add Employee")
        print("  2. View All Employees")
        print("  3. Remove Employee")
        print("  4. Search Employee by ID")
        print("  5. View Salary Statistics")
        print("  6. View Department Analytics")
        print("  7. Apply Department Increment")
        print("  8. Filter Employees by Salary Range")
        print("  9. Generate Sample Employees")
        print(" 10. Save Data to File")
        print(" 11. Load Data from File")
        print(" 12. Exit")
        print("-" * 70)

        choice = get_valid_input("Enter your choice (1-12): ", "choice", range(1, 13))

        if choice == "1":
            print("\n📝 ADD NEW EMPLOYEE")
            print("-" * 40)
            emp_id = get_valid_input("Enter Employee ID: ", "int", min_val=1)
            name = get_valid_input("Enter Employee Name: ", "string", min_val=2)
            department = get_valid_input("Enter Department: ", "string", min_val=2)
            salary = get_valid_input("Enter Salary ($): ", "float", min_val=0.01)

            payroll.add_employee(emp_id, name, department, salary)

        elif choice == "2":
            payroll.display_employees()

        elif choice == "3":
            payroll.display_employees()
            if payroll.employees:
                emp_id = get_valid_input("\nEnter Employee ID to remove: ", "int", min_val=1)
                payroll.remove_employee(emp_id)

        elif choice == "4":
            emp_id = get_valid_input("Enter Employee ID to search: ", "int", min_val=1)
            emp = payroll.get_employee(emp_id)
            if emp:
                print("\n🔍 EMPLOYEE FOUND:")
                print("-" * 40)
                print(f"ID: {emp.emp_id}")
                print(f"Name: {emp.name}")
                print(f"Department: {emp.department}")
                print(f"Salary: ${emp.salary:,.2f}")
            else:
                print(f"✗ No employee found with ID {emp_id}")

        elif choice == "5":
            payroll.display_statistics()

        elif choice == "6":
            payroll.display_department_analytics()

        elif choice == "7":
            payroll.display_employees()
            if payroll.employees:
                departments = payroll._get_unique_departments()
                print("\n🏢 Available Departments:")
                for i, dept in enumerate(departments, 1):
                    print(f"  {i}. {dept}")

                dept_choice = get_valid_input("Enter department name: ", "string", min_val=2)
                percentage = get_valid_input("Enter increment percentage: ", "float", min_val=0)

                payroll.apply_department_increment(dept_choice, percentage)

        elif choice == "8":
            print("\n🔍 FILTER EMPLOYEES BY SALARY")
            print("-" * 40)
            min_salary = get_valid_input("Enter minimum salary ($): ", "float", min_val=0)
            max_salary = get_valid_input("Enter maximum salary ($): ", "float", min_val=0)

            filtered = payroll.filter_by_salary(min_salary, max_salary)
            if filtered:
                print(f"\n✓ Found {len(filtered)} employees:")
                print("\n" + "=" * 80)
                print(f"{'ID':<8} {'Name':<20} {'Department':<15} {'Salary':>15}")
                print("-" * 80)
                for emp in filtered:
                    print(f"{emp.emp_id:<8} {emp.name:<20} {emp.department:<15} ${emp.salary:>14,.2f}")
                print("=" * 80)
            else:
                print(f"✗ No employees found in salary range ${min_salary:,.2f} - ${max_salary:,.2f}")

        elif choice == "9":
            print("\n🎲 GENERATE SAMPLE EMPLOYEES")
            print("-" * 40)
            payroll.generate_sample_employees()

        elif choice == "10":
            payroll._save_to_file()
            print("✓ Data saved successfully!")

        elif choice == "11":
            payroll._load_from_file()

        elif choice == "12":
            print("\n👋 Thank you for using the Payroll System!")
            print("Goodbye!")
            break

        input("\nPress Enter to continue...")


def main():
    """Main function to run the payroll system"""
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n✗ An unexpected error occurred: {e}")
        print("Please restart the application.")


if __name__ == "__main__":
    main()