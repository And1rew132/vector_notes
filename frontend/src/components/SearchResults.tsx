import { Badge, Box, Heading, Stack, Text } from '@chakra-ui/react';
import type { NoteSearchResult } from '../types';

interface SearchResultsProps {
  results: NoteSearchResult[];
  title?: string;
}

export function SearchResults({ results, title = 'Search Results' }: SearchResultsProps) {
  if (results.length === 0) {
    return null;
  }

  return (
    <Box bg="white" p={4} borderRadius="md" shadow="sm">
      <Heading as="h3" size="md" mb={3}>
        {title}
      </Heading>
      <Stack spacing={3}>
        {results.map(({ note, score }, index) => (
          <Box key={`${note.id}-${index}`} borderWidth="1px" borderRadius="md" p={3}>
            <Stack direction="row" justify="space-between" align="center" mb={1}>
              <Text fontWeight="semibold">{note.title}</Text>
              <Badge colorScheme="blue">{score.toFixed(2)}</Badge>
            </Stack>
            <Text mb={2}>{note.content}</Text>
            <Stack direction="row" spacing={2} wrap="wrap">
              {note.tags.map((tag) => (
                <Badge key={tag} colorScheme="purple" variant="outline">
                  {tag}
                </Badge>
              ))}
            </Stack>
          </Box>
        ))}
      </Stack>
    </Box>
  );
}
