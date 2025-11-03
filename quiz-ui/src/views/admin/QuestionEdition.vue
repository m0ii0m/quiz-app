<script setup>
import { onMounted, reactive, ref, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import quizApiService from '@/services/QuizApiService';
import ImageUpload from '@/components/ImageUpload.vue';
import AdminHeader from '@/components/AdminHeader.vue';

const route = useRoute();
const router = useRouter();

// Mode automatique selon la route : new => create, sinon edit
const isCreate = computed(() => route.path.endsWith('/new'));
const questionId = computed(() => route.params.id);

// --- Formulaire réactif ---
const form = reactive({
  position: 1,
  title: '',
  text: '',
  image: '',
  answers: [
    { text: '', isCorrect: false },
    { text: '', isCorrect: false },
    { text: '', isCorrect: false },
    { text: '', isCorrect: false },
  ],
});

const loading = ref(false);
const errorMsg = ref('');

// --- Chargement si on est en mode edit ---
async function loadQuestion() {
  if (isCreate.value) return;
  loading.value = true;
  try {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }

    //const resp = await quizApiService.call('get', `/questions/${questionId.value}`, null, token);
    const resp = await quizApiService.getQuestionById(questionId.value);
    const q = resp?.data;
    if (!q) throw new Error('Question introuvable');

    // Clone dans form (pas de props ici, mais on copie quand même proprement)
    form.position = q.position ?? 1;
    form.title = q.title ?? '';
    form.text = q.text ?? '';
    form.image = q.image ?? '';
    // Forçage pour avoir 4 réponses
    const arr = (q.possibleAnswers ?? []).slice(0, 4);
    while (arr.length < 4) arr.push({ text: '', isCorrect: false });
    form.answers = arr;
  } catch (e) {
    console.error(e);
    errorMsg.value = 'Impossible de charger la question.';
  } finally {
    loading.value = false;
  }
}

function imageFileChangedHandler(b64String) {
  form.image = b64String || '';
}

function toggleCorrect(idx) {
  form.answers.forEach((a, i) => {
    a.isCorrect = i === idx ? !a.isCorrect : false;
  });
}

// --- Validation minimale ---
function validate() {
  if (!Number.isInteger(Number(form.position)) || Number(form.position) < 1)
    return 'Position invalide.';
  if (!form.title.trim()) return 'Titre requis.';
  if (!form.text.trim()) return 'Intitulé requis.';
  if (form.answers.length !== 4) return 'Il faut exactement 4 réponses.';
  if (form.answers.some((a) => !a.text.trim())) return 'Chaque réponse doit avoir un intitulé.';
  if (!form.answers.some((a) => a.isCorrect)) return 'Choisissez la réponse correcte.';
  return null;
}

// --- Sauvegarde (POST si create, PUT si edit) ---
async function save() {
  const err = validate();
  if (err) {
    errorMsg.value = err;
    return;
  }

  const token = localStorage.getItem('token');
  if (!token) {
    router.push('/login');
    return;
  }

  const payload = {
    position: Number(form.position),
    title: form.title.trim(),
    text: form.text.trim(),
    image: form.image || null,
    possibleAnswers: form.answers.map((a) => ({
      text: a.text.trim(),
      isCorrect: !!a.isCorrect,
    })),
  };

  try {
    if (isCreate.value) {
      await quizApiService.postQuestions(payload, token);
    } else {
      await quizApiService.updateQuestionById(questionId.value, payload, token);
    }
    router.push('/admin/questions');
  } catch (e) {
    console.error(e);
    errorMsg.value = `Erreur lors de la sauvegarde`;
  }
}

function cancel() {
  router.push('/admin/questions');
}

onMounted(async () => {
  const token = localStorage.getItem('token');
  if (!token) {
    router.push('/login');
    return;
  }
  await loadQuestion();
});
</script>

<template>
  <AdminHeader />
  <div class="container edition-container">
    <h2 class="my-4">{{ isCreate ? 'Créer une question' : 'Éditer la question' }}</h2>

    <div v-if="loading" class="loading">Chargement…</div>
    <div v-else>
      <div class="form-group">
        <label>Position</label>
        <input type="number" v-model="form.position" min="1" />
      </div>

      <div class="form-group">
        <label>Titre</label>
        <input type="text" v-model="form.title" placeholder="Titre de la question" />
      </div>

      <div class="form-group">
        <label>Intitulé</label>
        <textarea rows="3" v-model="form.text" placeholder="Énoncé de la question"></textarea>
      </div>

      <div class="form-group">
        <label>Image (optionnel)</label>
        <ImageUpload @file-change="imageFileChangedHandler" :fileDataUrl="form.image" />
        <div v-if="form.image" class="mt-2">
          <img :src="form.image" class="img-preview" alt="aperçu" />
        </div>
      </div>

      <div class="form-group">
        <label>Réponses (4 exactement)</label>
      </div>

      <div v-for="(a, i) in form.answers" :key="i" class="answer-group">
        <div class="answer-inputs">
          <input
            type="checkbox"
            :checked="a.isCorrect"
            @change="toggleCorrect(i)"
            :id="`ans-${i}`"
          />
          <label :for="`ans-${i}`">Correcte</label>
          <input type="text" v-model="a.text" :placeholder="`Réponse #${i + 1}`" />
        </div>
      </div>

      <p v-if="errorMsg" class="error-msg">{{ errorMsg }}</p>

      <div class="actions">
        <button class="cancel-btn" @click="cancel">Annuler</button>
        <button class="save-btn" @click="save">Sauvegarder</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.edition-container {
  max-width: 720px;
  margin: auto;
  padding: 20px;
  color: #ecf0f1;
}

h2 {
  font-family: 'Creepster', cursive;
  color: #9b59b6;
  text-align: center;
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

.form-group {
  margin-bottom: 20px;
}

label {
  display: block;
  margin-bottom: 5px;
  color: #9b59b6;
  font-weight: bold;
}

input[type='text'],
input[type='number'],
textarea {
  width: 100%;
  padding: 10px;
  background-color: #333;
  border: 1px solid #9b59b6;
  color: #ecf0f1;
  border-radius: 5px;
}

.img-preview {
  max-height: 200px;
  border: 2px solid #9b59b6;
  border-radius: 5px;
}

.answer-group {
  border: 1px solid #555;
  padding: 10px;
  margin-bottom: 10px;
  border-radius: 5px;
}

.answer-inputs {
  display: flex;
  align-items: center;
  gap: 10px;
}

.answer-inputs input[type='checkbox'] {
  width: 20px;
  height: 20px;
}

.actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
  gap: 10px;
}

button {
  font-family: 'Creepster', cursive;
  border: none;
  padding: 10px 20px;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 1.2em;
  border-radius: 5px;
}

.cancel-btn {
  background-color: #7f8c8d;
  color: white;
}

.cancel-btn:hover {
  background-color: #95a5a6;
}

.save-btn {
  background-color: #27ae60;
  color: white;
}

.save-btn:hover {
  background-color: #2ecc71;
}
</style>
