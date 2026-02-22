import random
import copy
from .models import Subject, Room, TimeSlot, Timetable, TimetableEntry, TeacherSubject
from accounts.models import Teacher, Batch

class GeneticAlgorithm:
    def __init__(self, population_size=50, generations=100, mutation_rate=0.1):
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        
    def generate_timetable(self, semester, academic_year):
        # Get all required data
        subjects = Subject.objects.filter(semester=semester)
        teachers = Teacher.objects.all()
        rooms = Room.objects.all()
        batches = Batch.objects.filter(semester=semester)
        time_slots = TimeSlot.objects.all()
        
        # Create initial population
        population = []
        for _ in range(self.population_size):
            individual = self.create_random_individual(subjects, teachers, rooms, batches, time_slots)
            population.append(individual)
        
        # Evolution process
        for generation in range(self.generations):
            # Calculate fitness for each individual
            fitness_scores = [self.calculate_fitness(individual) for individual in population]
            
            # Selection and crossover
            new_population = []
            for _ in range(self.population_size // 2):
                parent1 = self.tournament_selection(population, fitness_scores)
                parent2 = self.tournament_selection(population, fitness_scores)
                child1, child2 = self.crossover(parent1, parent2)
                new_population.extend([child1, child2])
            
            # Mutation
            for individual in new_population:
                if random.random() < self.mutation_rate:
                    self.mutate(individual)
            
            population = new_population
        
        # Return best individual
        fitness_scores = [self.calculate_fitness(individual) for individual in population]
        best_individual = population[fitness_scores.index(max(fitness_scores))]
        
        return self.save_timetable(best_individual, semester, academic_year)
    
    def create_random_individual(self, subjects, teachers, rooms, batches, time_slots):
        individual = []
        
        for batch in batches:
            batch_subjects = subjects.filter(department=batch.department)
            
            for subject in batch_subjects:
                # Get teachers who can teach this subject
                available_teachers = Teacher.objects.filter(
                    department=subject.department
                )
                
                if not available_teachers:
                    continue
                
                # Determine number of classes needed based on credit hours
                classes_needed = subject.credit_hours
                if subject.subject_type == 'lab':
                    classes_needed = classes_needed // 2  # Labs are 2-hour slots
                
                for _ in range(classes_needed):
                    if available_teachers:
                        teacher = random.choice(available_teachers)
                    else:
                        continue
                    
                    suitable_rooms = rooms.filter(room_type=subject.subject_type)
                    if not suitable_rooms:
                        suitable_rooms = rooms.filter(room_type='classroom')
                    
                    if suitable_rooms:
                        room = random.choice(suitable_rooms)
                    else:
                        continue
                        
                    time_slot = random.choice(time_slots)
                    
                    individual.append({
                        'subject': subject,
                        'teacher': teacher,
                        'batch': batch,
                        'room': room,
                        'time_slot': time_slot
                    })
        
        return individual
    
    def calculate_fitness(self, individual):
        fitness = 100
        conflicts = self.check_conflicts(individual)
        
        # Penalize conflicts
        fitness -= len(conflicts['teacher_conflicts']) * 10
        fitness -= len(conflicts['room_conflicts']) * 10
        fitness -= len(conflicts['batch_conflicts']) * 5
        
        # Reward good distribution
        fitness += self.calculate_distribution_score(individual)
        
        return max(0, fitness)
    
    def check_conflicts(self, individual):
        conflicts = {
            'teacher_conflicts': [],
            'room_conflicts': [],
            'batch_conflicts': []
        }
        
        # Group by time slot
        time_slot_groups = {}
        for entry in individual:
            slot_key = f"{entry['time_slot'].day}_{entry['time_slot'].slot_number}"
            if slot_key not in time_slot_groups:
                time_slot_groups[slot_key] = []
            time_slot_groups[slot_key].append(entry)
        
        # Check conflicts within each time slot
        for slot_entries in time_slot_groups.values():
            teachers_in_slot = {}
            rooms_in_slot = {}
            batches_in_slot = {}
            
            for entry in slot_entries:
                # Teacher conflicts
                teacher_id = entry['teacher'].id
                if teacher_id in teachers_in_slot:
                    conflicts['teacher_conflicts'].append(entry)
                else:
                    teachers_in_slot[teacher_id] = entry
                
                # Room conflicts
                room_id = entry['room'].id
                if room_id in rooms_in_slot:
                    conflicts['room_conflicts'].append(entry)
                else:
                    rooms_in_slot[room_id] = entry
                
                # Batch conflicts
                batch_id = entry['batch'].id
                if batch_id in batches_in_slot:
                    conflicts['batch_conflicts'].append(entry)
                else:
                    batches_in_slot[batch_id] = entry
        
        return conflicts
    
    def calculate_distribution_score(self, individual):
        score = 0
        
        # Check teacher workload distribution
        teacher_workload = {}
        for entry in individual:
            teacher_id = entry['teacher'].id
            teacher_workload[teacher_id] = teacher_workload.get(teacher_id, 0) + 1
        
        # Penalize overloaded teachers
        for teacher_id, workload in teacher_workload.items():
            teacher = Teacher.objects.get(id=teacher_id)
            if workload <= teacher.max_hours_per_week:
                score += 5
            else:
                score -= (workload - teacher.max_hours_per_week) * 3
        
        return score
    
    def tournament_selection(self, population, fitness_scores, tournament_size=3):
        tournament_indices = random.sample(range(len(population)), tournament_size)
        tournament_fitness = [fitness_scores[i] for i in tournament_indices]
        winner_index = tournament_indices[tournament_fitness.index(max(tournament_fitness))]
        return population[winner_index]
    
    def crossover(self, parent1, parent2):
        crossover_point = random.randint(1, min(len(parent1), len(parent2)) - 1)
        child1 = parent1[:crossover_point] + parent2[crossover_point:]
        child2 = parent2[:crossover_point] + parent1[crossover_point:]
        return child1, child2
    
    def mutate(self, individual):
        if not individual:
            return
        
        # Random mutation: change one random entry
        mutation_index = random.randint(0, len(individual) - 1)
        entry = individual[mutation_index]
        
        # Mutate time slot
        time_slots = list(TimeSlot.objects.all())
        entry['time_slot'] = random.choice(time_slots)
        
        # Mutate room (keep same type)
        rooms = Room.objects.filter(room_type=entry['subject'].subject_type)
        if rooms:
            entry['room'] = random.choice(rooms)
    
    def save_timetable(self, individual, semester, academic_year):
        # Create timetable
        timetable = Timetable.objects.create(
            name=f"Generated Timetable - Semester {semester}",
            semester=semester,
            academic_year=academic_year
        )
        
        # Save entries
        for entry in individual:
            TimetableEntry.objects.create(
                timetable=timetable,
                time_slot=entry['time_slot'],
                subject=entry['subject'],
                teacher=entry['teacher'],
                batch=entry['batch'],
                room=entry['room']
            )
        
        return timetable