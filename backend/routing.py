import models
def assign_employee(db, department):
    employees = db.query(models.Employee).filter(
        models.Employee.department == department,
        models.Employee.availability == "Available"
    ).all()

    if not employees:
        return None

    employees.sort(key=lambda x: (x.current_load, x.avg_resolution_time))

    selected = employees[0]
    selected.current_load += 1

    return selected.name
