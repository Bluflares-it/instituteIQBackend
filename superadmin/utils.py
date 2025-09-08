from django.forms.models import model_to_dict
from django.core.exceptions import ObjectDoesNotExist

# ✅ Create
def create_instance(model, data: dict):
    instance = model.objects.create(**data)
    return model_to_dict(instance)

# ✅ Fetch All
def get_all_instances(model):
    return [model_to_dict(obj) for obj in model.objects.all()]

# ✅ Fetch One
def get_instance(model, **filters):
    try:
        obj = model.objects.get(**filters)
        return model_to_dict(obj)
    except ObjectDoesNotExist:
        return None

# ✅ Update (bulk safe)
def update_instance(model, filters: dict, data: dict):
    objs = model.objects.filter(**filters)
    if not objs.exists():
        return None

    updated_objs = []
    for obj in objs:
        for key, value in data.items():
            field = model._meta.get_field(key)

            if field.many_to_many:  
                m2m_field = getattr(obj, key)

                # If IDs are passed, add them along with existing
                existing_ids = list(m2m_field.values_list("id", flat=True))
                new_ids = []

                for v in value:
                    if isinstance(v, int):  # assume ID
                        new_ids.append(v)
                    else:  # assume name/string → create new batch
                        related_model = field.related_model
                        new_obj, _ = related_model.objects.get_or_create(name=v)
                        new_ids.append(new_obj.id)

                final_ids = set(existing_ids + new_ids)
                m2m_field.set(final_ids)

            else:
                setattr(obj, key, value)

        obj.save()
        updated_objs.append(model_to_dict(obj))

    return updated_objs

# ✅ Delete (bulk safe)
def delete_instance(model, **filters):
    objs = model.objects.filter(**filters)
    count, _ = objs.delete()
    return count  # number of deleted records
