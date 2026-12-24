import { readdir } from 'node:fs/promises';
import { join } from 'node:path';
import type { APIRoute } from 'astro';
import sharp from 'sharp';

// Light versions of the illustrations: the pipeline commits PNGs of about 2 MB.
const FOLDER = join(process.cwd(), 'public/images');
const WIDTHS = [640, 1280];

export async function getStaticPaths() {
  const images = (await readdir(FOLDER)).filter((name) => name.endsWith('.png'));
  return [
    { params: { file: 'avatar' }, props: { name: 'avatar.jpg', width: 144 } },
    ...images.flatMap((name) =>
      WIDTHS.map((width) => ({
        params: { file: `${name.slice(0, -4)}-${width}` },
        props: { name, width },
      }))
    ),
  ];
}

/** Imagen sometimes letterboxes its scene: how many rows are bars, from the top and the bottom. */
async function bars(image: sharp.Sharp): Promise<[number, number]> {
  const { data, info } = await image.clone().greyscale().raw().toBuffer({ resolveWithObject: true });
  const limit = Math.floor(info.height / 6);
  const isBar = (row: number) => {
    let dark = 0;
    for (let x = 0; x < info.width; x++) if (data[row * info.width * info.channels + x * info.channels] < 14) dark++;
    return dark > info.width * 0.95;
  };
  let top = 0;
  while (top < limit && isBar(top)) top++;
  let bottom = 0;
  while (bottom < limit && isBar(info.height - 1 - bottom)) bottom++;
  // The first rows after a bar are blended with it.
  return [top && top + 4, bottom && bottom + 4];
}

export const GET: APIRoute = async ({ props }) => {
  const image = sharp(join(FOLDER, props.name));
  const send = (webp: Buffer) =>
    new Response(new Uint8Array(webp), { headers: { 'Content-Type': 'image/webp' } });
  if (props.name === 'avatar.jpg') {
    return send(await image.rotate().resize(props.width, props.width).webp({ quality: 82 }).toBuffer());
  }
  const { width = 0, height = 0 } = await image.metadata();
  const [top, bottom] = await bars(image);
  // The image model often leaves a pale smudge in a corner of the editions' pictures.
  const edge = /^\d{4}-/.test(props.name) ? Math.round(width * 0.025) : 0;
  const webp = await image
    .extract({
      left: edge,
      top: top + edge,
      width: width - 2 * edge,
      height: height - top - bottom - 2 * edge,
    })
    .resize(props.width, Math.round((props.width * 9) / 16), { fit: 'cover' })
    .webp({ quality: 78 })
    .toBuffer();
  return send(webp);
};
