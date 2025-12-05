import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='AnomalyEvent',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('anomaly_type', models.CharField(choices=[('drought', 'Sécheresse'), ('flood', 'Inondation'), ('disease', 'Maladie'), ('pest', 'Ravageur'), ('nutrient', 'Carence')], max_length=20)),
                ('severity', models.IntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(10)])),
                ('detected_at', models.DateTimeField(auto_now_add=True)),
                ('is_resolved', models.BooleanField(default=False)),
            ],
            options={
                'db_table': 'anomaly_events',
                'ordering': ['-detected_at'],
            },
        ),
        migrations.CreateModel(
            name='User',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('password', models.CharField(max_length=128, verbose_name='password')),
                ('last_login', models.DateTimeField(blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status')),
                ('email', models.EmailField(max_length=254, unique=True)),
                ('username', models.CharField(blank=True, max_length=150)),
                ('first_name', models.CharField(blank=True, max_length=150)),
                ('last_name', models.CharField(blank=True, max_length=150)),
                ('role', models.CharField(choices=[('admin', 'Administrateur'), ('farmer', 'Agriculteur'), ('technician', 'Technicien')], default='farmer', max_length=20)),
                ('phone', models.CharField(blank=True, max_length=20)),
                ('is_active', models.BooleanField(default=True)),
                ('is_staff', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('groups', models.ManyToManyField(blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.group', verbose_name='groups')),
                ('user_permissions', models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.permission', verbose_name='user permissions')),
            ],
            options={
                'verbose_name': 'Utilisateur',
                'verbose_name_plural': 'Utilisateurs',
                'db_table': 'users',
            },
        ),
        migrations.CreateModel(
            name='AgentRecommendation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('recommendation_text', models.TextField()),
                ('recommendation_type', models.CharField(choices=[('irrigation', 'Irrigation'), ('fertilizer', 'Fertilisation'), ('pesticide', 'Traitement'), ('harvest', 'Récolte'), ('other', 'Autre')], max_length=20)),
                ('generated_at', models.DateTimeField(auto_now_add=True)),
                ('applied', models.BooleanField(default=False)),
                ('anomaly', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='recommendations', to='core.anomalyevent')),
            ],
            options={
                'db_table': 'agent_recommendations',
                'ordering': ['-generated_at'],
            },
        ),
        migrations.CreateModel(
            name='FarmProfile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100)),
                ('location', models.CharField(max_length=200)),
                ('total_area_hectares', models.DecimalField(decimal_places=2, max_digits=8)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='farms', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Profil de ferme',
                'verbose_name_plural': 'Profils de ferme',
                'db_table': 'farm_profiles',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='FieldPlot',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('plot_id', models.CharField(max_length=20, unique=True)),
                ('crop_type', models.CharField(max_length=50)),
                ('soil_type', models.CharField(choices=[('clay', 'Argileux'), ('sandy', 'Sableux'), ('loam', 'Limoneux'), ('silt', 'Silt')], max_length=20)),
                ('area_hectares', models.DecimalField(decimal_places=2, max_digits=6)),
                ('planting_date', models.DateField()),
                ('farm', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='plots', to='core.farmprofile')),
            ],
            options={
                'verbose_name': 'Parcelle',
                'verbose_name_plural': 'Parcelles',
                'db_table': 'field_plots',
                'ordering': ['plot_id'],
            },
        ),
        migrations.CreateModel(
            name='Sensor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('sensor_id', models.CharField(max_length=30, unique=True)),
                ('sensor_type', models.CharField(choices=[('temperature', 'Température'), ('humidity', 'Humidité sol'), ('ph', 'pH'), ('light', 'Lumière'), ('moisture', 'Humidité air')], max_length=20)),
                ('installed_date', models.DateField(auto_now_add=True)),
                ('is_active', models.BooleanField(default=True)),
                ('latitude', models.DecimalField(blank=True, decimal_places=6, max_digits=9, null=True)),
                ('longitude', models.DecimalField(blank=True, decimal_places=6, max_digits=9, null=True)),
                ('plot', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sensors', to='core.fieldplot')),
            ],
            options={
                'db_table': 'sensors',
                'ordering': ['-installed_date'],
            },
        ),
        migrations.CreateModel(
            name='SensorReading',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('timestamp', models.DateTimeField(auto_now_add=True, db_index=True)),
                ('value', models.FloatField(validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(1000)])),
                ('sensor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='readings', to='core.sensor')),
            ],
            options={
                'db_table': 'sensor_readings',
                'ordering': ['-timestamp'],
            },
        ),
        migrations.AddField(
            model_name='anomalyevent',
            name='reading',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='anomaly', to='core.sensorreading'),
        ),
        migrations.AddIndex(
            model_name='farmprofile',
            index=models.Index(fields=['owner'], name='farm_profil_owner_i_932979_idx'),
        ),
        migrations.AddIndex(
            model_name='farmprofile',
            index=models.Index(fields=['name'], name='farm_profil_name_632986_idx'),
        ),
        migrations.AddIndex(
            model_name='fieldplot',
            index=models.Index(fields=['farm'], name='field_plots_farm_id_fcc87d_idx'),
        ),
        migrations.AddIndex(
            model_name='fieldplot',
            index=models.Index(fields=['plot_id'], name='field_plots_plot_id_e1c2f8_idx'),
        ),
        migrations.AddIndex(
            model_name='fieldplot',
            index=models.Index(fields=['crop_type'], name='field_plots_crop_ty_a2cc15_idx'),
        ),
        migrations.AlterUniqueTogether(
            name='fieldplot',
            unique_together={('farm', 'plot_id')},
        ),
        migrations.AddIndex(
            model_name='sensor',
            index=models.Index(fields=['plot'], name='sensors_plot_id_0f5832_idx'),
        ),
        migrations.AddIndex(
            model_name='sensor',
            index=models.Index(fields=['sensor_id'], name='sensors_sensor__4ea36a_idx'),
        ),
        migrations.AddIndex(
            model_name='sensor',
            index=models.Index(fields=['sensor_type'], name='sensors_sensor__b33258_idx'),
        ),
        migrations.AddIndex(
            model_name='sensor',
            index=models.Index(fields=['is_active'], name='sensors_is_acti_9fc02d_idx'),
        ),
        migrations.AddIndex(
            model_name='sensorreading',
            index=models.Index(fields=['sensor'], name='sensor_read_sensor__85d3ba_idx'),
        ),
        migrations.AddIndex(
            model_name='sensorreading',
            index=models.Index(fields=['timestamp'], name='sensor_read_timesta_56e803_idx'),
        ),
        migrations.AddIndex(
            model_name='sensorreading',
            index=models.Index(fields=['sensor', '-timestamp'], name='sensor_read_sensor__ecf3b4_idx'),
        ),
        migrations.AddIndex(
            model_name='anomalyevent',
            index=models.Index(fields=['anomaly_type'], name='anomaly_eve_anomaly_7a3fba_idx'),
        ),
        migrations.AddIndex(
            model_name='anomalyevent',
            index=models.Index(fields=['is_resolved'], name='anomaly_eve_is_reso_fd1388_idx'),
        ),
        migrations.AddIndex(
            model_name='anomalyevent',
            index=models.Index(fields=['detected_at'], name='anomaly_eve_detecte_c44159_idx'),
        ),
    ]
