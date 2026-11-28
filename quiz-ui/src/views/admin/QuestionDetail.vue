<script setup>
import { onMounted, ref, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import quizApiService from '@/services/QuizApiService';
import AdminHeader from '@/components/AdminHeader.vue';

const route = useRoute();
const router = useRouter();

const id = computed(() => route.params.id);
const loading = ref(false);
const errorMsg = ref('');
const question = ref(null);

onMounted(async () => {
  const token = localStorage.getItem('token');
  if (!token) {
    router.push('/login');
    return;
  }
  await loadQuestion();
});

async function loadQuestion() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const token = localStorage.getItem('token');
    const resp = await quizApiService.getQuestionById(id.value, token);
    question.value = resp?.data ?? null;
    if (!question.value) throw new Error('Question introuvable');
  } catch (e) {
    console.error(e);
    errorMsg.value = 'Impossible de charger la question.';
  } finally {
    loading.value = false;
  }
}

function editQuestion() {
  router.push(`/admin/questions/${id.value}/edit`);
}

async function deleteQuestion() {
  if (!confirm('Supprimer cette question ?')) return;
  try {
    const token = localStorage.getItem('token');
    await quizApiService.deleteQuestionById(id.value, token);
    router.push('/admin/questions');
  } catch (e) {
    console.error(e);
    errorMsg.value = 'Erreur lors de la suppression.';
  }
}
</script>

<template>
  <AdminHeader />
  <div class="container question-detail-container">
    <h2 class="my-4">Détail de la question</h2>

    <div v-if="loading" class="loading">Chargement…</div>
    <p v-if="errorMsg" class="error-msg">{{ errorMsg }}</p>

    <div v-if="!loading && question">
      <div class="actions">
        <button class="edit-btn" @click="editQuestion">Éditer</button>
        <button class="delete-btn" @click="deleteQuestion">Supprimer</button>
      </div>

      <h4 class="mb-1">#{{ question.position }} — {{ question.title }}</h4>
      <p class="text-muted">{{ question.text }}</p>

      <div v-if="question.image" class="mb-3">
        <img :src="question.image" class="img-fluid rounded" alt="image" />
      </div>

      <h5 class="mt-3">Réponses</h5>
      <ul class="list-group">
        <li v-for="(a, i) in question.possibleAnswers" :key="i" class="list-group-item">
          <span>{{ a.text }}</span>
          <span v-if="a.isCorrect" class="badge correct-badge">Correcte</span>
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.question-detail-container {
  max-width: 900px;
  margin: auto;
  padding: 20px;
  color: #ecf0f1;
}

h2,
h4,
h5 {
  font-family: 'Creepster', cursive;
  color: #9b59b6;
}

.loading,
.error-msg {
  text-align: center;
  padding: 20px;
  font-size: 1.2em;
}

.error-msg {
  color: #e74c3c;
}

.actions {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 20px;
  gap: 10px;
}

button {
  font-family: 'Creepster', cursive;
  border: none;
  padding: 10px 15px;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 1.1em;
}

.edit-btn {
  background-color: #8e44ad;
  color: white;
}

.edit-btn:hover {
  background-color: #9b59b6;
}

.delete-btn {
  background-color: #c0392b;
  color: white;
}

.delete-btn:hover {
  background-color: #e74c3c;
}

.img-fluid {
  max-height: 240px;
  border: 2px solid #9b59b6;
  border-radius: 5px;
}

.list-group-item {
  background-color: #333;
  border-color: #9b59b6;
  color: #ecf0f1;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.correct-badge {
  background-color: #27ae60;
  color: white;
  font-family: sans-serif;
  font-size: 0.9em;
}
</style>
