from django.forms.models import model_to_dict
from django.core.exceptions import ObjectDoesNotExist

# ✅ Create
def create_instance(model, data: dict):
    instance = model.objects.create(**data)
    return model_to_dict(instance)

# ✅ Fetch All
from django.forms.models import model_to_dict

def serialize_instance(obj):
    data = model_to_dict(obj)

    # Expand ManyToMany fields into list of dicts
    for field in obj._meta.many_to_many:
        related_objects = getattr(obj, field.name).all()
        data[field.name] = [model_to_dict(rel) for rel in related_objects]

    # Expand ForeignKey fields (optional)
    for field in obj._meta.fields:
        if field.is_relation and field.many_to_one:
            related_obj = getattr(obj, field.name)
            if related_obj:
                data[field.name] = model_to_dict(related_obj)

    return data


def get_all_instances(model):
    return [serialize_instance(obj) for obj in model.objects.all()]

# ✅ Fetch One
def get_instance(model, **filters):
    try:
        obj = model.objects.get(**filters)
        return model_to_dict(obj)
    except ObjectDoesNotExist:
        return None

from django.forms.models import model_to_dict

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

                existing_ids = list(m2m_field.values_list("id", flat=True))
                new_ids = []

                for v in value:
                    if isinstance(v, int):  # assume ID
                        new_ids.append(v)
                    elif isinstance(v, dict):  # payload dict
                        related_model = field.related_model
                        obj_new, _ = related_model.objects.get_or_create(
                            name=v.get("name"), defaults=v
                        )
                        new_ids.append(obj_new.id)
                    else:  # assume name
                        related_model = field.related_model
                        obj_new, _ = related_model.objects.get_or_create(name=v)
                        new_ids.append(obj_new.id)

                
                # final_ids = set(existing_ids + new_ids) #To add the all data to the field
                final_ids = set( new_ids) #To replace the field data

                m2m_field.set(final_ids)

            else:
                setattr(obj, key, value)

        obj.save()

        # ✅ convert including m2m as list of dicts
        obj_dict = model_to_dict(obj)
        for field in obj._meta.many_to_many:
            related_objects = getattr(obj, field.name).all()
            obj_dict[field.name] = [model_to_dict(rel) for rel in related_objects]

        updated_objs.append(obj_dict)

    return updated_objs

# ✅ Delete (bulk safe)
def delete_instance(model, **filters):
    objs = model.objects.filter(**filters)
    count, _ = objs.delete()
    return count  # number of deleted records
