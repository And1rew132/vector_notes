import { useCallback, useEffect, useState } from 'react';
import {
  Alert,
  AlertDescription,
  AlertIcon,
  Box,
  Container,
  Divider,
  Grid,
  GridItem,
  Heading,
  Spinner,
  Stack,
  Text,
} from '@chakra-ui/react';

import { api } from './api/client';
import { NoteForm } from './components/NoteForm';
import { NoteList } from './components/NoteList';
import { SearchBar } from './components/SearchBar';
import { SearchResults } from './components/SearchResults';
import type { Note, NoteSearchResult } from './types';

export function App() {
  const [notes, setNotes] = useState<Note[]>([]);
  const [loadingNotes, setLoadingNotes] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [isSearching, setIsSearching] = useState(false);
  const [searchResults, setSearchResults] = useState<NoteSearchResult[]>([]);
  const [resultsTitle, setResultsTitle] = useState<string>('Search Results');
  const [error, setError] = useState<string | null>(null);

  const loadNotes = useCallback(async () => {
    setLoadingNotes(true);
    try {
      const data = await api.listNotes();
      setNotes(data);
      setError(null);
    } catch (err) {
      console.error(err);
      setError('Failed to load notes. Check that the backend is running.');
    } finally {
      setLoadingNotes(false);
    }
  }, []);

  useEffect(() => {
    void loadNotes();
  }, [loadNotes]);

  const handleCreate = async ({ title, content, tags }: { title: string; content: string; tags: string[] }) => {
    setIsSaving(true);
    try {
      const note = await api.createNote({ title, content, tags });
      setNotes((existing) => [note, ...existing]);
      setError(null);
    } catch (err) {
      console.error(err);
      setError('Unable to save note.');
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.deleteNote(id);
      setNotes((existing) => existing.filter((note) => note.id !== id));
      setSearchResults((existing) => existing.filter((item) => item.note.id !== id));
    } catch (err) {
      console.error(err);
      setError('Unable to delete note.');
    }
  };

  const handleSearch = async (query: string) => {
    setIsSearching(true);
    try {
      const results = await api.searchNotes({ query, top_k: 10 });
      setSearchResults(results);
      setResultsTitle(`Results for "${query}"`);
      setError(null);
    } catch (err) {
      console.error(err);
      setError('Search failed.');
    } finally {
      setIsSearching(false);
    }
  };

  const handleSimilar = async (id: number) => {
    setIsSearching(true);
    try {
      const results = await api.similarNotes(id, 5);
      const source = notes.find((note) => note.id === id);
      setResultsTitle(source ? `Similar to: ${source.title}` : 'Similar notes');
      setSearchResults(results);
      setError(null);
    } catch (err) {
      console.error(err);
      setError('Unable to fetch similar notes.');
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <Box bg="gray.50" minH="100vh" py={10}>
      <Container maxW="6xl">
        <Stack spacing={8}>
          <Stack spacing={2} textAlign="center">
            <Heading size="2xl">Vector Notes</Heading>
            <Text color="gray.600">Capture ideas and find them instantly with semantic search.</Text>
          </Stack>

          {error && (
            <Alert status="error" borderRadius="md">
              <AlertIcon />
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}

          <Grid templateColumns={{ base: '1fr', lg: '1fr 1fr' }} gap={6} alignItems="start">
            <GridItem>
              <NoteForm onSubmit={handleCreate} isSubmitting={isSaving} />
            </GridItem>
            <GridItem>
              <Stack spacing={4}>
                <SearchBar onSearch={handleSearch} isSearching={isSearching} />
                <Box bg="white" p={4} borderRadius="md" shadow="sm">
                  <Text fontSize="sm" color="gray.600">
                    Tip: integrate these endpoints with ChatGPT actions to create and retrieve notes programmatically.
                  </Text>
                </Box>
              </Stack>
            </GridItem>
          </Grid>

          <Divider />

          <Stack spacing={4}>
            <Heading size="md">Your Notes</Heading>
            {loadingNotes ? (
              <Stack align="center" py={10}>
                <Spinner size="lg" />
                <Text color="gray.500">Loading notes...</Text>
              </Stack>
            ) : (
              <NoteList notes={notes} onDelete={handleDelete} onSimilar={handleSimilar} />
            )}
          </Stack>

          <SearchResults results={searchResults} title={resultsTitle} />
        </Stack>
      </Container>
    </Box>
  );
}
