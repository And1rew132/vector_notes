import {
  Badge,
  Box,
  Heading,
  HStack,
  IconButton,
  Stack,
  Text,
  VStack,
} from '@chakra-ui/react';
import { DeleteIcon, SearchIcon } from '@chakra-ui/icons';
import type { Note } from '../types';

interface NoteListProps {
  notes: Note[];
  onDelete: (id: number) => Promise<void> | void;
  onSimilar: (id: number) => Promise<void> | void;
}

export function NoteList({ notes, onDelete, onSimilar }: NoteListProps) {
  if (notes.length === 0) {
    return (
      <Box bg="white" p={6} borderRadius="md" shadow="sm" textAlign="center">
        <Text color="gray.500">No notes yet. Start by adding your first idea!</Text>
      </Box>
    );
  }

  return (
    <VStack spacing={4} align="stretch">
      {notes.map((note) => (
        <Box key={note.id} bg="white" p={4} borderRadius="md" shadow="sm">
          <HStack justify="space-between" align="start" mb={2}>
            <Heading as="h3" size="md">
              {note.title}
            </Heading>
            <HStack spacing={2}>
              <IconButton
                aria-label="Find similar notes"
                icon={<SearchIcon />}
                size="sm"
                variant="ghost"
                onClick={() => onSimilar(note.id)}
              />
              <IconButton
                aria-label="Delete note"
                icon={<DeleteIcon />}
                size="sm"
                variant="ghost"
                colorScheme="red"
                onClick={() => onDelete(note.id)}
              />
            </HStack>
          </HStack>
          <Text mb={3}>{note.content}</Text>
          <Stack direction="row" wrap="wrap" spacing={2}>
            {note.tags.map((tag) => (
              <Badge key={tag} colorScheme="purple" variant="subtle">
                {tag}
              </Badge>
            ))}
          </Stack>
          <Text mt={3} fontSize="sm" color="gray.500">
            Updated {new Date(note.updated_at).toLocaleString()}
          </Text>
        </Box>
      ))}
    </VStack>
  );
}
