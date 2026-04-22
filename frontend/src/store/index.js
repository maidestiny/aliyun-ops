import { ref, computed } from 'vue'

const globalSearch = ref('')
const searchType = ref('all') // all, ecs, rds, oss

const setGlobalSearch = (value) => {
  globalSearch.value = value
}

const getGlobalSearch = computed(() => globalSearch.value)

const setSearchType = (type) => {
  searchType.value = type
}

const getSearchType = computed(() => searchType.value)

export {
  globalSearch,
  searchType,
  setGlobalSearch,
  getGlobalSearch,
  setSearchType,
  getSearchType
}