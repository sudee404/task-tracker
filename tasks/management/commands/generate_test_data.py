import random
from datetime import timedelta
from django.utils import timezone
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faker import Faker
from tasks.models import Task, STATUS_CHOICES, PRIORITY_CHOICES


class Command(BaseCommand):
    help = 'Generate fake test data for Tasks application'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--users',
            type=int,
            default=5,
            help='Number of fake users to create (default: 5)'
        )
        parser.add_argument(
            '--tasks',
            type=int,
            default=50,
            help='Number of fake tasks to create (default: 50)'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='testpass123',
            help='Password for all fake users (default: testpass123)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing tasks before generating new ones'
        )
        parser.add_argument(
            '--clear-users',
            action='store_true',
            help='Clear existing fake users before generating new ones'
        )
        parser.add_argument(
            '--no-superuser',
            action='store_true',
            help='Do not create a superuser'
        )
    
    def handle(self, *args, **options):
        fake = Faker()
        
        # Generate users
        users = self.generate_users(
            fake, 
            options['users'], 
            options['password'], 
            options['clear_users']
        )
        
        # Generate tasks
        tasks = self.generate_tasks(
            fake, 
            users, 
            options['tasks'], 
            options['clear']
        )
        
        # Display summary
        self.display_summary(users, tasks)
    
    def generate_users(self, fake, num_users, password, clear_existing):
        """Generate fake users."""
        self.stdout.write(self.style.HTTP_INFO(f'Generating {num_users} fake users...'))
        
        if clear_existing:
            # Delete only fake users (not superusers or staff)
            fake_users = User.objects.filter(
                is_superuser=False,
                username__startswith='user_'
            )
            count = fake_users.count()
            fake_users.delete()
            self.stdout.write(self.style.WARNING(f'Deleted {count} existing fake users.'))
        
        users = []
        for i in range(num_users):
            # Create unique username
            username = f'{fake.user_name()}'
            
            # Ensure username is unique
            while User.objects.filter(username=username).exists():
                username = f'{fake.user_name()}{random.randint(1000, 9999)}'
            
            # Create user
            user = User.objects.create_user(
                username=username,
                email=fake.unique.email(),
                password=password,
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                is_staff=random.choice([True, False]),
                is_active=True
            )
            
            # Add to list
            users.append(user)
            
            # Progress indicator
            if (i + 1) % 5 == 0:
                self.stdout.write(f'  Created {i + 1}/{num_users} users...')
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(users)} users'))
        return users
    
    def generate_tasks(self, fake, users, num_tasks, clear_existing):
        """Generate fake tasks."""
        self.stdout.write(self.style.HTTP_INFO(f'Generating {num_tasks} fake tasks...'))
        
        if clear_existing:
            # Delete all existing tasks
            count = Task.objects.count()
            Task.objects.all().delete()
            self.stdout.write(self.style.WARNING(f'Deleted {count} existing tasks.'))
        
        tasks = []
        today = timezone.now().date()
        
        # Different types of task titles for variety
        task_templates = [
            "{verb} {noun} for {client}",
            "{adjective} {noun} {action}",
            "{verb} the {project} {noun}",
            "Review {client}'s {noun}",
            "Complete {adjective} {task_type} report",
            "{action} meeting with {client}",
            "Update {project} documentation",
            "{verb} {number} {noun} tasks",
            "Prepare {adjective} presentation",
            "Analyze {client} {task_type} data"
        ]
        
        task_verbs = ["Create", "Update", "Review", "Analyze", "Prepare", 
                     "Complete", "Send", "Design", "Implement", "Test"]
        task_nouns = ["report", "document", "presentation", "feature", "module",
                     "design", "code", "plan", "strategy", "budget"]
        task_adjectives = ["monthly", "quarterly", "annual", "urgent", "important",
                          "critical", "detailed", "comprehensive", "preliminary"]
        task_actions = ["preparation", "analysis", "review", "implementation", 
                       "testing", "deployment", "monitoring"]
        task_clients = ["Acme Corp", "Globex", "Soylent", "Initech", "Umbrella Corp",
                       "Stark Industries", "Wayne Enterprises", "Oscorp"]
        task_projects = ["Project Phoenix", "Operation Thunder", "Initiative Alpha",
                        "Project Beta", "Operation Gamma", "The Delta Initiative"]
        task_types = ["sales", "marketing", "development", "operations", "finance", 
                     "HR", "customer support"]
        
        for i in range(num_tasks):
            # Select random user as creator
            created_by = random.choice(users)
            
            # Select assigned_to (70% chance of being assigned, could be creator or another user)
            assigned_to = None
            if random.random() < 0.7:
                if random.random() < 0.3:  # 30% chance creator assigns to themselves
                    assigned_to = created_by
                else:
                    # Assign to a random user (could be same as creator)
                    assigned_to = random.choice(users)
            
            # Generate title from template
            template = random.choice(task_templates)
            title = template.format(
                verb=random.choice(task_verbs),
                noun=random.choice(task_nouns),
                adjective=random.choice(task_adjectives),
                action=random.choice(task_actions),
                client=random.choice(task_clients),
                project=random.choice(task_projects),
                task_type=random.choice(task_types),
                number=random.randint(1, 10)
            )
            
            # Generate description
            description = fake.paragraph(nb_sentences=random.randint(2, 5))
            
            # Random status with weighted distribution
            status_weights = [0.3, 0.4, 0.3]  # 30% pending, 40% in_progress, 30% complete
            status = random.choices(
                [STATUS_CHOICES.PENDING, STATUS_CHOICES.IN_PROGRESS, STATUS_CHOICES.COMPLETE],
                weights=status_weights
            )[0]
            
            # Random priority with weighted distribution
            priority_weights = [0.2, 0.5, 0.3]  # 20% low, 50% medium, 30% high
            priority = random.choices(
                [PRIORITY_CHOICES.LOW, PRIORITY_CHOICES.MEDIUM, PRIORITY_CHOICES.HIGH],
                weights=priority_weights
            )[0]
            
            # Random due date (some past, some present, some future)
            due_date = None
            if random.random() < 0.8:  # 80% of tasks have due dates
                days_offset = random.randint(-5, 60)  # -30 to +60 days from today
                due_date = today + timedelta(days=days_offset)
            
            # Create task
            task = Task.objects.create(
                title=title[:200],  # Ensure it doesn't exceed max_length
                description=description,
                status=status,
                priority=priority,
                due_date=due_date,
                assigned_to=assigned_to,
                created_by=created_by,
                created_at=timezone.now() - timedelta(days=random.randint(0, 90))
            )
            
            # Update updated_at for some tasks
            if random.random() < 0.6:  # 60% of tasks have been updated
                task.updated_at = task.created_at + timedelta(
                    days=random.randint(0, (timezone.now() - task.created_at).days)
                )
                task.save(update_fields=['updated_at'])
            
            tasks.append(task)
            
            # Progress indicator
            if (i + 1) % 10 == 0:
                self.stdout.write(f'  Created {i + 1}/{num_tasks} tasks...')
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(tasks)} tasks'))
        return tasks
    
    def create_superuser(self):
        """Create a superuser for testing."""
        self.stdout.write(self.style.HTTP_INFO('Creating/checking superuser...'))
        
        # Check if superuser already exists
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write(self.style.SUCCESS('✓ Created superuser: admin/admin123'))
        else:
            self.stdout.write(self.style.WARNING('⚠ Superuser "admin" already exists'))
    
    def display_summary(self, users, tasks):
        """Display summary of created data."""
        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.SUCCESS('DATA GENERATION COMPLETE'))
        self.stdout.write('='*50)
        
        # User summary
        self.stdout.write('\n📊 USER SUMMARY:')
        self.stdout.write(f'  Total users created: {len(users)}')
        staff_users = [u for u in users if u.is_staff]
        self.stdout.write(f'  Staff users: {len(staff_users)}')
        
        # Task summary
        self.stdout.write('\n📊 TASK SUMMARY:')
        self.stdout.write(f'  Total tasks created: {len(tasks)}')
        
        # Task status breakdown
        status_counts = {status[0]: 0 for status in STATUS_CHOICES.choices}
        for task in tasks:
            status_counts[task.status] += 1
        
        for status_code, status_label in STATUS_CHOICES.choices:
            count = status_counts.get(status_code, 0)
            percentage = (count / len(tasks)) * 100 if tasks else 0
            self.stdout.write(f'    {status_label}: {count} ({percentage:.1f}%)')
        
        # Priority breakdown
        priority_counts = {priority[0]: 0 for priority in PRIORITY_CHOICES.choices}
        for task in tasks:
            priority_counts[task.priority] += 1
        
        self.stdout.write('\n  Priority distribution:')
        for priority_code, priority_label in PRIORITY_CHOICES.choices:
            count = priority_counts.get(priority_code, 0)
            percentage = (count / len(tasks)) * 100 if tasks else 0
            self.stdout.write(f'    {priority_label}: {count} ({percentage:.1f}%)')
        
        # Due date breakdown
        overdue = len([t for t in tasks if t.due_date and t.due_date < timezone.now().date()])
        today = len([t for t in tasks if t.due_date and t.due_date == timezone.now().date()])
        upcoming = len([t for t in tasks if t.due_date and t.due_date > timezone.now().date()])
        no_due_date = len([t for t in tasks if not t.due_date])
        
        self.stdout.write('\n  Due dates:')
        self.stdout.write(f'    Overdue: {overdue}')
        self.stdout.write(f'    Due today: {today}')
        self.stdout.write(f'    Upcoming: {upcoming}')
        self.stdout.write(f'    No due date: {no_due_date}')
        
        # Created by distribution
        self.stdout.write('\n  Created by distribution (top 5):')
        creator_counts = {}
        for task in tasks:
            creator = task.created_by.username
            creator_counts[creator] = creator_counts.get(creator, 0) + 1
        
        sorted_creators = sorted(creator_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        for creator, count in sorted_creators:
            percentage = (count / len(tasks)) * 100
            self.stdout.write(f'    {creator}: {count} ({percentage:.1f}%)')
        
        # Login credentials
        self.stdout.write('\n🔐 LOGIN CREDENTIALS:')
        self.stdout.write('  Superuser: admin / admin123')
        self.stdout.write('  Regular users: username / testpass123')
        self.stdout.write('  (Check the database for specific usernames)')
        
        self.stdout.write('\n✅ All done! You can now login and test the application.')