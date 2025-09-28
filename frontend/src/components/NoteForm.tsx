import { useState, type FormEvent } from 'react';
import { Button, HStack, Input, Stack, Textarea } from '@chakra-ui/react';

interface NoteFormProps {
  onSubmit: (values: { title: string; content: string; tags: string[] }) => Promise<void> | void;
  isSubmitting?: boolean;
}

export function NoteForm({ onSubmit, isSubmitting = false }: NoteFormProps) {
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [tagsInput, setTagsInput] = useState('');

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    const trimmedTitle = title.trim();
    const trimmedContent = content.trim();
    if (!trimmedTitle || !trimmedContent) {
      return;
    }

    const tags = tagsInput
      .split(',')
      .map((tag) => tag.trim())
      .filter((tag) => tag.length > 0);

    await onSubmit({ title: trimmedTitle, content: trimmedContent, tags });

    setTitle('');
    setContent('');
    setTagsInput('');
  };

  return (
    <Stack as="form" onSubmit={handleSubmit} spacing={3} bg="white" p={4} borderRadius="md" shadow="sm">
      <Input
        placeholder="Note title"
        value={title}
        onChange={(event) => setTitle(event.target.value)}
        isRequired
      />
      <Textarea
        placeholder="Capture your note or idea"
        value={content}
        onChange={(event) => setContent(event.target.value)}
        rows={5}
        isRequired
      />
      <Input
        placeholder="Tags (comma separated)"
        value={tagsInput}
        onChange={(event) => setTagsInput(event.target.value)}
      />
      <HStack justify="flex-end">
        <Button type="submit" colorScheme="purple" isLoading={isSubmitting} loadingText="Saving">
          Save Note
        </Button>
      </HStack>
    </Stack>
  );
}
